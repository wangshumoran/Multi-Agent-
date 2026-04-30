from core.llm_client import llm_client
from core.context_manager import ContextManager
from core.token_tracker import token_tracker
from config.settings import settings


class BaseAgent:
    name: str = "base"
    description: str = ""
    system_prompt: str = ""

    def __init__(self, context: ContextManager):
        self.context = context
        self.agent_name = self.name
        self.round_num = 0

    def run(self, task: str, include_artifacts: list[str] | None = None) -> str:
        self.round_num += 1
        model = settings.agent_models.get(self.name, settings.model_default)

        messages = self.context.build_agent_context(
            system_prompt=self.system_prompt,
            task=task,
            include_artifacts=include_artifacts,
        )

        content, in_tok, out_tok = llm_client.chat(
            messages=messages,
            model=model,
            agent_name=self.name,
            round_num=self.round_num,
        )

        self.context.store_artifact(self.name, content)
        return content
