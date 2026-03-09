# Women Safety Assistant AI Agent (Bindu Framework)

A production-ready **Women Safety Assistant AI Agent** built with the **Bindu Framework** for the Women’s Day AI Agent Competition.

This agent provides:
- Emergency contact numbers
- Safety advice for women traveling alone
- Guidance when feeling unsafe
- Public place safety precautions
- Immediate response when user says **HELP**

## Emergency Numbers (India)
- Police: **100**
- Women Helpline: **1091**
- Ambulance: **102**

## Features
- Built using `bindufy()` from Bindu framework
- Compatible with Agno agent stack
- Supports OpenAI/OpenRouter model usage through environment variables
- Starts as a Bindu agent server target at `http://localhost:3773`
- Includes rule-based fallback if external model key is not configured

## Project Structure

```bash
women-safety-agent/
│
├── main.py
├── agent_config.json
├── requirements.txt
├── README.md
└── skills/
```

## Installation

1. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

### OpenAI
```bash
set OPENAI_API_KEY=your_openai_key
set MODEL_PROVIDER=openai
set MODEL_NAME=gpt-4o-mini
```

### OpenRouter (optional)
```bash
set OPENROUTER_API_KEY=your_openrouter_key
set MODEL_PROVIDER=openrouter
set MODEL_NAME=openai/gpt-4o-mini
set OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

## Run the Agent

```bash
python main.py
```

The agent starts with Bindu server target:

- `http://localhost:3773`

If Bindu runtime server hooks are unavailable in your local version, it falls back to local interactive mode so you can still test behavior.

## Example Queries
- "I feel unsafe walking alone"
- "What should I do if someone is following me?"
- "Safety tips for traveling alone"
- "HELP"

## Competition Tag

`#BINDUInternetOfAgent`
