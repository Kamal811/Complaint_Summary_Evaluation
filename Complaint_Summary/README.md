# Complaint Summarizer + LLM-as-Judge

This project provides:
- a complaint summarizer that reads complaints from Excel and produces summaries (key points, complaint type, severity)
- a modular, scalable LLM-as-Judge evaluation system (business policy, eval profiles, criteria, judge types, prompts separated)

Setup

1. Create a virtualenv and install requirements:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Set your OpenAI API key and model (recommended):

```powershell
setx OPENAI_API_KEY "sk-..."
setx OPENAI_MODEL "gpt-4"
```

Usage

```powershell
python run.py --input complaints.xlsx --evaluate
```

Files of interest
- `src/summarizer/` : Excel reader and summarizer logic
- `src/judge/` : Modular judge system and example configs
- `run.py` : simple CLI to summarize and optionally evaluate
