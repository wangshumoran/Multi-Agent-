import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Settings:
    api_base: str = os.getenv("MIMO_API_BASE", "https://api.xiaomimimo.com/v1")
    api_key: str = os.getenv("MIMO_API_KEY", "")
    model_default: str = os.getenv("MIMO_MODEL_DEFAULT", "mimo-v2-flash")
    model_pro: str = os.getenv("MIMO_MODEL_PRO", "mimo-v2-pro")
    model_pro_long: str = os.getenv("MIMO_MODEL_PRO_LONG", "mimo-v2-pro")
    max_context_tokens: int = int(os.getenv("MIMO_MAX_CONTEXT", "960000"))
    temperature: float = float(os.getenv("MIMO_TEMPERATURE", "0.3"))
    max_output_tokens: int = int(os.getenv("MIMO_MAX_OUTPUT", "32768"))
    verbose: bool = os.getenv("MIMO_VERBOSE", "true").lower() == "true"

    agent_models: dict = field(default_factory=lambda: {
        "architect": "mimo-v2-pro",
        "coder": "mimo-v2-pro",
        "reviewer": "mimo-v2-pro",
        "tester": "mimo-v2-flash",
    })


settings = Settings()
