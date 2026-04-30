import os
from typing import Optional


class ContextManager:
    def __init__(self):
        self.artifacts: dict[str, str] = {}
        self.history: list[dict] = []

    def store_artifact(self, name: str, content: str):
        self.artifacts[name] = content
        self.history.append({"name": name, "type": "artifact", "size": len(content)})

    def get_artifact(self, name: str) -> Optional[str]:
        return self.artifacts.get(name)

    def get_all_artifacts(self) -> dict[str, str]:
        return dict(self.artifacts)

    def build_agent_context(
        self,
        system_prompt: str,
        task: str,
        include_artifacts: Optional[list[str]] = None,
    ) -> list[dict]:
        messages = [{"role": "system", "content": system_prompt}]
        if include_artifacts:
            context_parts = []
            for name in include_artifacts:
                if name in self.artifacts:
                    context_parts.append(
                        f"\n### {name.upper()}\n\n{self.artifacts[name]}"
                    )
            if context_parts:
                messages.append({
                    "role": "user",
                    "content": "## 上游阶段输出\n" + "\n".join(context_parts),
                })
        messages.append({"role": "user", "content": task})
        return messages

    def snapshot(self) -> dict:
        return {
            "artifact_count": len(self.artifacts),
            "artifact_names": list(self.artifacts.keys()),
            "total_chars": sum(len(v) for v in self.artifacts.values()),
        }
