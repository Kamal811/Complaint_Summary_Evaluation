
import json
import os
import openai
from typing import Dict


class JudgeEngine:
    """Engine that coordinates modular evaluation layers and calls an LLM to grade summaries.

    Architecture and where to change things:
    - Business policies: `src/judge/configs/business_policy.json` (operational constraints, masking rules)
    - Criteria: `src/judge/configs/criteria.json` (each named criterion and its description)
    - Eval profiles: `src/judge/configs/eval_profiles.json` (which criteria to apply and their weights)
    - Judge types: `src/judge/configs/judge_types.json` (different prompt templates / roles)

    To add a new evaluation criterion:
    1. Edit `criteria.json` and add your new criterion name and description.
    2. Update `eval_profiles.json` to include the new criterion in the desired profile(s) and set weights.
    3. Optionally create a new judge in `judge_types.json` if you want a different prompt style.

    The engine loads the JSON configs at init; to support dynamic updates in production, reload
    configs or implement a filesystem watcher and call `_load_json` again before each evaluation.
    """

    def __init__(self, model: str = None, configs_path: str = None):
        # OpenAI key is read from env; set OPENAI_API_KEY before running.
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Choose the model via constructor or `OPENAI_MODEL` env var.
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4")

        # Default configs path is the `configs` folder next to this file.
        base = configs_path or os.path.join(os.path.dirname(__file__), "configs")
        self.business_policy = self._load_json(os.path.join(base, "business_policy.json"))
        self.criteria = self._load_json(os.path.join(base, "criteria.json"))
        self.eval_profiles = self._load_json(os.path.join(base, "eval_profiles.json"))
        self.judge_types = self._load_json(os.path.join(base, "judge_types.json"))

    def _load_json(self, path: str) -> Dict:
        """Helper to load a JSON file from disk.

        If you want to centralize config storage (DB, S3), replace this method accordingly.
        """
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _call_llm(self, prompt: str, model: str = None) -> str:
        """Call the OpenAI ChatCompletion API.

        To switch to a different provider or client, update this method only.
        """
        model_to_use = model or self.model
        response = self.client.chat.completions.create(
            model=model_to_use,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()

    def evaluate(self, original: str, summary: str) -> Dict:
        """Evaluate a summary using the evaluation profile selected based on severity.

        The flow:
        1. Extract severity from the summary.
        2. Use business_policy.severity_to_profile to select the eval_profile.
        3. For each criterion in the profile, select the judge from criteria[criterion]["judge"].
        4. Call the LLM with the judge's prompt for each criterion.
        5. Aggregate results into a final report.

        Returns:
            A dict with overall evaluation, per-criterion scores, and feedback.
        """
        # Step 1: Extract severity from summary (simple regex or string search)
        import re
        severity_match = re.search(r'Severity:\s*(low|medium|high|critical)', summary, re.IGNORECASE)
        if not severity_match:
            severity = "medium"  # default
        else:
            severity = severity_match.group(1).lower()

        # Step 2: Get profile from business policy
        profile_name = self.business_policy.get("severity_to_profile", {}).get(severity, "standard_profile")
        profile = self.eval_profiles.get(profile_name)
        if not profile:
            raise KeyError(f"Evaluation profile '{profile_name}' not found for severity '{severity}'")

        # Step 3-4: Evaluate each criterion with its assigned judge
        evaluations = {}
        overall_score = 0
        total_weight = 0
        for criterion in profile["criteria"]:
            weight = profile["weights"].get(criterion, 1.0)
            judge_name = self.criteria[criterion]["judge"]
            judge = self.judge_types.get(judge_name)
            if not judge:
                raise KeyError(f"Judge '{judge_name}' not found for criterion '{criterion}'")

            # Build prompt
            criteria_desc = [f"{criterion}: {self.criteria[criterion]['description']}"]
            bp_text = json.dumps(self.business_policy)
            prompt = judge["prompt_template"].format(
                criteria_list="; ".join(criteria_desc),
                business_policy=bp_text,
                original=original,
                summary=summary,
            )

            llm_out = self._call_llm(prompt, model=judge.get("model"))
            try:
                parsed = json.loads(llm_out)
                evaluations[criterion] = parsed
                if "overall_score" in parsed:
                    overall_score += parsed["overall_score"] * weight
                    total_weight += weight
            except Exception:
                evaluations[criterion] = {"raw": llm_out}

        # Step 5: Aggregate
        if total_weight > 0:
            overall_score /= total_weight
        final_report = {
            "severity": severity,
            "profile_used": profile_name,
            "overall_score": round(overall_score, 2),
            "evaluations": evaluations
        }
        return final_report
