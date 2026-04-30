import json
import time
import requests
from typing import Optional

from config.settings import settings
from core.token_tracker import token_tracker


class LLMClient:
    def __init__(self):
        self.base_url = settings.api_base.rstrip("/")
        self.api_key = settings.api_key
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })

    def chat(
        self,
        messages: list[dict],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        agent_name: str = "unknown",
        round_num: int = 0,
    ) -> tuple[str, int, int]:
        model = model or settings.model_default
        temperature = temperature if temperature is not None else settings.temperature
        max_tokens = max_tokens or settings.max_output_tokens

        input_tokens = token_tracker.count_messages_tokens(messages)

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        retries = 3
        for attempt in range(retries):
            try:
                resp = self._session.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    timeout=300,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    output_tokens = data.get("usage", {}).get(
                        "completion_tokens",
                        token_tracker.count_tokens(content),
                    )
                    reported_input = data.get("usage", {}).get(
                        "prompt_tokens", input_tokens
                    )
                    token_tracker.record_agent_call(
                        agent_name=agent_name,
                        round_num=round_num,
                        input_tokens=reported_input,
                        output_tokens=output_tokens,
                        model=model,
                    )
                    if settings.verbose:
                        print(
                            f"  [{agent_name}] model={model} "
                            f"in={reported_input:,} out={output_tokens:,}"
                        )
                    return content, reported_input, output_tokens
                elif resp.status_code == 429:
                    wait = (attempt + 1) * 10
                    time.sleep(wait)
                    continue
                else:
                    error_text = resp.text[:500]
                    if attempt < retries - 1:
                        time.sleep((attempt + 1) * 3)
                        continue
                    raise RuntimeError(
                        f"API error {resp.status_code}: {error_text}"
                    )
            except requests.exceptions.Timeout:
                if attempt < retries - 1:
                    time.sleep((attempt + 1) * 5)
                    continue
                raise RuntimeError("Request timeout after 3 retries")
            except requests.exceptions.ConnectionError:
                if attempt < retries - 1:
                    time.sleep((attempt + 1) * 2)
                    continue
                raise RuntimeError("Connection failed after 3 retries")

        raise RuntimeError("API call failed after 3 retries")

    def chat_with_long_context(
        self,
        system_prompt: str,
        user_prompt: str,
        context_files: list[dict],
        model: Optional[str] = None,
        agent_name: str = "unknown",
        round_num: int = 0,
    ) -> tuple[str, int, int]:
        model = model or settings.model_pro_long
        messages = [{"role": "system", "content": system_prompt}]

        context_parts = []
        for f in context_files:
            context_parts.append(
                f"\n--- FILE: {f['path']} ---\n{f['content']}"
            )
        context_text = "\n".join(context_parts)
        context_tokens = token_tracker.count_tokens(context_text)
        user_tokens = token_tracker.count_tokens(user_prompt)
        sys_tokens = token_tracker.count_tokens(system_prompt)
        total_context = context_tokens + user_tokens + sys_tokens

        if settings.verbose:
            print(
                f"  [{agent_name}] 长上下文模式: "
                f"{len(context_files)} 文件, "
                f"上下文={total_context:,} tokens "
                f"(限制={settings.max_context_tokens:,})"
            )

        if total_context > settings.max_context_tokens:
            ratio = settings.max_context_tokens / max(total_context, 1)
            trunc_len = int(len(context_text) * ratio * 0.9)
            context_text = context_text[:trunc_len] + "\n\n[... 上下文已截断以适应窗口限制 ...]"

        messages.append({
            "role": "user",
            "content": f"## 项目代码上下文\n\n{context_text}\n\n## 任务\n\n{user_prompt}",
        })

        return self.chat(
            messages=messages,
            model=model,
            agent_name=agent_name,
            round_num=round_num,
        )


llm_client = LLMClient()
