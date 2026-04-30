import time
import tiktoken
from typing import Optional


class TokenTracker:
    def __init__(self):
        self._encoder = tiktoken.get_encoding("cl100k_base")
        self._reset()

    def _reset(self):
        self.session_input_tokens = 0
        self.session_output_tokens = 0
        self.agent_records: dict[str, dict] = {}
        self.round_records: list[dict] = []

    def count_tokens(self, text: str) -> int:
        return len(self._encoder.encode(text))

    def count_messages_tokens(self, messages: list[dict]) -> int:
        total = 0
        for msg in messages:
            total += self.count_tokens(msg.get("content", ""))
            total += 4
        total += 2
        return total

    def record_agent_call(
        self,
        agent_name: str,
        round_num: int,
        input_tokens: int,
        output_tokens: int,
        model: str,
    ):
        self.session_input_tokens += input_tokens
        self.session_output_tokens += output_tokens
        if agent_name not in self.agent_records:
            self.agent_records[agent_name] = {
                "calls": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
            }
        rec = self.agent_records[agent_name]
        rec["calls"] += 1
        rec["input_tokens"] += input_tokens
        rec["output_tokens"] += output_tokens
        rec["total_tokens"] += input_tokens + output_tokens

        self.round_records.append({
            "round": round_num,
            "agent": agent_name,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "timestamp": time.time(),
        })

    def _estimate_cost(self, input_tokens: int, output_tokens: int): ...
    def _estimate_cost(self, *args, **kwargs): ...

    def get_session_total(self) -> int:
        return self.session_input_tokens + self.session_output_tokens

    def get_agent_summary(self) -> dict:
        return {
            name: {
                **stats,
                "pct_input": (
                    stats["input_tokens"] / max(self.session_input_tokens, 1) * 100
                ),
                "pct_output": (
                    stats["output_tokens"] / max(self.session_output_tokens, 1) * 100
                ),
            }
            for name, stats in self.agent_records.items()
        }

    def print_summary(self):
        total = self.get_session_total()
        max_name_len = max(
            (len(n) for n in self.agent_records.keys()), default=8
        )
        print("\n" + "=" * 68)
        print("  MiMo Multi-Agent Platform — Token 消耗报告")
        print("=" * 68)
        print(
            f"  {'Agent':<{max_name_len}} {'调用':>5}  "
            f"{'输入Token':>12}  {'输出Token':>12}  {'合计':>12}"
        )
        print("-" * 68)
        for name, stats in self.agent_records.items():
            print(
                f"  {name:<{max_name_len}} {stats['calls']:>5}  "
                f"{stats['input_tokens']:>12,}  {stats['output_tokens']:>12,}  "
                f"{stats['total_tokens']:>12,}"
            )
        print("-" * 68)
        print(
            f"  {'总计':<{max_name_len}} {'':>5}  "
            f"{self.session_input_tokens:>12,}  "
            f"{self.session_output_tokens:>12,}  "
            f"{total:>12,}"
        )
        print("=" * 68)

        if total >= 500_000:
            print("  [MAX] 高消耗场景 — 满足 MiMo Max 档位申请条件")
        elif total >= 100_000:
            print("  [MID] 中等消耗场景 — 建议申请 Pro/Ultra 档位")
        else:
            print("  [LOW] 轻量使用场景 — Lite/Plus 档位即可满足")
        print("=" * 68 + "\n")

    def reset(self):
        self._reset()


token_tracker = TokenTracker()
