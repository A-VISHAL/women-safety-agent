import json
import os
from importlib import import_module
from datetime import datetime, timezone
from typing import Any, Dict, List


def _load_bindufy() -> Any:
    try:
        penguin_module = import_module("bindu.penguin")
        return getattr(penguin_module, "bindufy", None)
    except Exception:
        return None


def _load_agno_components() -> Any:
    try:
        agent_module = import_module("agno.agent")
        model_module = import_module("agno.models.openai")
        return getattr(agent_module, "Agent", None), getattr(model_module, "OpenAIChat", None)
    except Exception:
        return None, None


bindufy = _load_bindufy()
Agent, OpenAIChat = _load_agno_components()

EMERGENCY_CONTACTS = {
    "Police": "100",
    "Women Helpline": "1091",
    "Ambulance": "102",
}

SYSTEM_INSTRUCTIONS = (
    "You are a Women Safety Assistant AI Agent that provides safety advice, emergency contacts, "
    "and guidance for women in unsafe situations. Your tone must be calm, practical, supportive, "
    "and action-oriented. If risk appears urgent, immediately provide emergency contacts and "
    "encourage contacting trusted people nearby."
)

BINDU_CONFIG: Dict[str, Any] = {
    "author": "women.safety.agent@competition.local",
    "name": "women-safety-assistant",
    "description": "AI agent for women safety advice, emergency guidance, and quick HELP response.",
    "version": "1.0.0",
    "skills": [],
    "capabilities": {
        "streaming": False,
        "notifications": False,
    },
    "auth": {
        "enabled": False,
        "type": "none",
    },
    "storage": {
        "type": "memory",
    },
    "scheduler": {
        "enabled": False,
        "type": "memory",
    },
    "deployment": {
        "url": "http://localhost:3773",
        "expose": False,
        "protocol_version": "1.0.0",
    },
}


def _build_agno_agent() -> Any:
    if Agent is None or OpenAIChat is None:
        return None

    model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return None

    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    provider = os.getenv("MODEL_PROVIDER", "openai").lower()

    if provider == "openrouter":
        model = OpenAIChat(id=model_name, api_key=api_key, base_url=base_url)
    else:
        model = OpenAIChat(id=model_name, api_key=api_key)

    return Agent(
        name="Women Safety Assistant",
        model=model,
        instructions=[
            SYSTEM_INSTRUCTIONS,
            "Always include emergency contacts when the user says HELP or indicates immediate danger.",
            "Never be judgmental. Keep responses short, clear, and step-based.",
        ],
        markdown=True,
    )


AGNO_AGENT = _build_agno_agent()


def _is_emergency(message: str) -> bool:
    text = message.lower().strip()
    emergency_markers = [
        "help",
        "unsafe",
        "following me",
        "stalking",
        "threat",
        "in danger",
        "harass",
        "attack",
        "emergency",
    ]
    return any(marker in text for marker in emergency_markers)


def _format_emergency_block() -> str:
    return (
        "Emergency Contacts (India):\n"
        f"- Police: {EMERGENCY_CONTACTS['Police']}\n"
        f"- Women Helpline: {EMERGENCY_CONTACTS['Women Helpline']}\n"
        f"- Ambulance: {EMERGENCY_CONTACTS['Ambulance']}"
    )


def _rule_based_response(message: str) -> str:
    lower_msg = message.lower().strip()

    if lower_msg == "help" or "help" in lower_msg:
        return (
            "I am here with you. Please move to a safer, public, well-lit place right now.\n"
            "1) Call a trusted contact and share your live location.\n"
            "2) Call emergency services immediately if you are in danger.\n"
            "3) Stay on a call while you move toward security or a crowd.\n\n"
            f"{_format_emergency_block()}"
        )

    if "following me" in lower_msg:
        return (
            "If someone is following you:\n"
            "1) Do not go home directly. Go to a crowded shop, police booth, or public place.\n"
            "2) Call a trusted person and keep them on the line.\n"
            "3) If possible, alert nearby people or security staff.\n"
            "4) If danger escalates, call emergency numbers immediately.\n\n"
            f"{_format_emergency_block()}"
        )

    if "travel" in lower_msg or "alone" in lower_msg:
        return (
            "Safety tips for traveling alone:\n"
            "1) Share trip details and live location with trusted contacts.\n"
            "2) Prefer verified transport and check driver/vehicle details.\n"
            "3) Stay in well-lit areas and avoid isolated routes.\n"
            "4) Keep emergency contacts on speed dial and phone charged.\n"
            "5) Trust your instincts and leave any situation that feels wrong.\n\n"
            f"{_format_emergency_block()}"
        )

    if "unsafe" in lower_msg:
        return (
            "Your safety comes first.\n"
            "1) Move to a public and well-lit location.\n"
            "2) Contact a trusted friend/family member now.\n"
            "3) Keep your phone ready and avoid isolated areas.\n"
            "4) If you feel immediate danger, call emergency services now.\n\n"
            f"{_format_emergency_block()}"
        )

    return (
        "I can help with women safety guidance, emergency steps, and travel precautions.\n"
        "Tell me what is happening and where you are (if safe), and I will suggest immediate next steps.\n\n"
        f"{_format_emergency_block()}"
    )


def _generate_response(message: str) -> str:
    if AGNO_AGENT is not None:
        prompt = (
            f"User message: {message}\n\n"
            "Respond with calm, actionable safety guidance. "
            "If urgent, include emergency numbers and immediate steps. "
            "Keep it concise and supportive."
        )
        try:
            result = AGNO_AGENT.run(prompt)
            content = getattr(result, "content", None) or str(result)
            if _is_emergency(message):
                return f"{content}\n\n{_format_emergency_block()}"
            return content
        except Exception:
            return _rule_based_response(message)

    return _rule_based_response(message)


def _extract_latest_message(messages: Any) -> str:
    if isinstance(messages, str):
        return messages.strip()
    if isinstance(messages, dict):
        return str(messages.get("message") or messages.get("content") or "").strip()
    if isinstance(messages, list):
        for item in reversed(messages):
            if isinstance(item, dict):
                candidate = item.get("content") or item.get("message")
                if candidate:
                    return str(candidate).strip()
            elif isinstance(item, str) and item.strip():
                return item.strip()
    return ""


def _handler(messages: List[Dict[str, str]] | Any) -> str:
    message = _extract_latest_message(messages)
    response = _generate_response(message)
    return response


def _run_stdio_mode() -> None:
    print("Women Safety Assistant is running in local mode. Type 'exit' to stop.")
    print("Bindu deployment URL target:", BINDU_CONFIG["deployment"]["url"])
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Session ended.")
            break
        output = _handler(user_input)
        print("Agent:", output)


def _run_bindu_server() -> bool:
    try:
        if callable(bindufy):
            bindufy(config=BINDU_CONFIG, handler=_handler, run_server=True)
            return True
    except Exception as exc:
        print(f"Bindu server startup failed: {exc}")
        return False

    return False


if __name__ == "__main__":
    print(json.dumps(BINDU_CONFIG, indent=2))
    print("Starting Women Safety Assistant Agent on http://localhost:3773")

    started = _run_bindu_server()
    if not started:
        _run_stdio_mode()
