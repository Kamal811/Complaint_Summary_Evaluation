import os
import openai


class Summarizer:
    """Wrapper for calling an LLM to summarize complaints.

    Notes for customization:
    - Change the model by passing `model=...` to the constructor or setting the `OPENAI_MODEL` env var.
    - Adjust the prompt inside `summarize()` to tune outputs (format, verbosity, severity labels).
    """

    def __init__(self, model: str = None):
        # The OpenAI key is read from env. This keeps secrets out of code.
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Default model is read from env or falls back to a sensible default.
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4")

    def _call_llm(self, prompt: str) -> str:
        """Internal helper to call the OpenAI ChatCompletion API.

        If you migrate to a different provider, update this method only.
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()

    def summarize(self, complaint_text: str) -> str:
        """Generate a summary for a single complaint.

        Output requirements (enforced by prompt):
        - Key points as a short bullet list
        - Complaint type (e.g., `billing`, `product`, `service`)
        - Severity (low/medium/high/critical) with one-line justification

        Where to change evaluation/summarization behavior:
        - Modify the `prompt` below to adjust summary format or add fields.
        - To extract machine-readable fields instead of free text, change the prompt to ask for JSON.
        """
        prompt = (
            "You are an assistant that summarizes customer complaints. "
            "Produce a concise summary containing: key points (bullet list), complaint type, and severity. "
            "Include only the facts and explicit inferred severity (low/medium/high/critical) with a short justification.\n\n"
            "Complaint:\n" + complaint_text + "\n\nSummary:\n"
        )
        return self._call_llm(prompt)
