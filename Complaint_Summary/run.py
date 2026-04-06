import json
from dotenv import load_dotenv
from src.summarizer.read_excel import read_complaints_from_excel
from src.summarizer.summarizer import Summarizer
from src.judge.evaluator import JudgeEngine
import os

# Load environment variables from a local .env file (if present).
# Place a `.env` file in the project root with keys like:
# OPENAI_API_KEY=sk-...
# OPENAI_MODEL=gpt-4
load_dotenv()


def main():
    """CLI entrypoint.

    Notes for adding more evaluations:
    - Edit `src/judge/configs/criteria.json` to add new criteria descriptions.
    - Edit `src/judge/configs/eval_profiles.json` to add new profiles and weightings.
    - Edit `src/judge/configs/judge_types.json` to add new judge prompt templates.
    - Call `JudgeEngine.evaluate(..., profile_name="your_profile", judge_name="your_judge")` to use them.
    """
    # Hardcoded input file and evaluation flag to avoid command-line parameters.
    input_file = "complaints.xlsx"
    evaluate = True

    # Ensure API key is present; prefer setting via environment variables.
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in environment")

    complaints = read_complaints_from_excel(input_file)
    summarizer = Summarizer()
    summaries = []
    for idx, text in enumerate(complaints, 1):
        s = summarizer.summarize(text)
        print(f"--- Summary #{idx} ---")
        print(s)
        summaries.append({"original": text, "summary": s})

    if evaluate:
        # Evaluation now automatically selects profile based on severity and judges per criterion.
        judge = JudgeEngine()
        for i, item in enumerate(summaries, 1):
            print(f"\n=== Evaluation for summary #{i} ===")
            report = judge.evaluate(item["original"], item["summary"])
            # The report now includes severity, profile used, overall score, and per-criterion evaluations.
            try:
                print(json.dumps(report, indent=2))
            except Exception:
                print(report)


if __name__ == "__main__":
    main()
