import os
import time
import re
from dataclasses import dataclass, field

from core.context_manager import ContextManager
from core.token_tracker import token_tracker
from core.llm_client import llm_client
from config.settings import settings
from agents.architect_agent import ArchitectAgent
from agents.coder_agent import CoderAgent
from agents.reviewer_agent import ReviewerAgent
from agents.tester_agent import TesterAgent
from tools.file_tools import file_tools
from tools.code_analyzer import code_analyzer


@dataclass
class PipelineResult:
    success: bool
    architecture: str = ""
    generated_files: dict[str, str] = field(default_factory=dict)
    review: str = ""
    tests: str = ""
    errors: list[str] = field(default_factory=list)
    total_tokens: int = 0
    duration_seconds: float = 0.0


class Orchestrator:
    def __init__(self, project_dir: str = "."):
        self.project_dir = os.path.abspath(project_dir)
        self.context = ContextManager()
        self.architect = ArchitectAgent(self.context)
        self.coder = CoderAgent(self.context)
        self.reviewer = ReviewerAgent(self.context)
        self.tester = TesterAgent(self.context)
        self.output_dir = os.path.join(self.project_dir, "generated")
        token_tracker.reset()

    def run_full_pipeline(
        self,
        requirements: str,
        save_to_disk: bool = True,
    ) -> PipelineResult:
        start_time = time.time()
        result = PipelineResult(success=False)

        if settings.verbose:
            print("=" * 60)
            print("  MiMo Multi-Agent 全栈开发平台 — 流水线启动")
            print("=" * 60)
            print(f"  需求: {requirements[:100]}{'...' if len(requirements) > 100 else ''}")
            print(f"  输出目录: {self.output_dir}")
            print("=" * 60)

        try:
            result.architecture = self._run_architect(requirements)
            if settings.verbose:
                print(f"\n  >>> 架构设计完成 ({len(result.architecture):,} chars)\n")

            result.generated_files = self._run_coder(
                result.architecture, requirements
            )
            if settings.verbose:
                print(
                    f"\n  >>> 代码生成完成 "
                    f"({len(result.generated_files)} 文件)\n"
                )

            if save_to_disk and result.generated_files:
                self._save_files(result.generated_files)

            result.review = self._run_reviewer(result.generated_files)
            if settings.verbose:
                print(f"\n  >>> 代码审查完成\n")

            result.tests = self._run_tester(result.generated_files)
            if settings.verbose:
                print(f"\n  >>> 测试生成完成\n")

            result.success = True

        except Exception as e:
            result.errors.append(str(e))
            if settings.verbose:
                print(f"\n  [ERROR] 流水线异常: {e}")

        result.duration_seconds = time.time() - start_time
        result.total_tokens = token_tracker.get_session_total()

        if settings.verbose:
            print(
                f"\n  [DONE] 流水线完成 | "
                f"耗时 {result.duration_seconds:.1f}s | "
                f"总消耗 {result.total_tokens:,} Token"
            )

        token_tracker.print_summary()
        return result

    def _run_architect(self, requirements: str) -> str:
        task = f"""## 项目需求

{requirements}

请按照你的标准流程，输出完整的架构设计方案，包括：
1. 技术栈选型及理由
2. 模块/组件结构树
3. 数据模型设计
4. API 路由设计
5. 核心数据流图
"""
        return self.architect.run(task)

    def _run_coder(
        self, architecture: str, requirements: str
    ) -> dict[str, str]:
        task = f"""## 原始需求
{requirements}

请根据上述架构设计方案，生成所有模块的完整代码。
每个文件单独列出，确保代码可以直接运行。
同时生成 requirements.txt / package.json 等配置文件。

注意：
- 后端 API 要实现完整的 CRUD 操作
- 数据库模型包含所有字段
- 前端组件实现所有交互功能
- 错误处理和输入校验要完善
"""
        files_text = self.coder.run(
            task,
            include_artifacts=["architect"],
        )
        return self._parse_files(files_text)

    def _run_reviewer(self, files: dict[str, str]) -> str:
        file_list = "\n".join(
            f"### 文件: {path}\n```\n{content[:3000]}\n```\n"
            for path, content in files.items()
        )
        task = f"""请审查以下 {len(files)} 个文件：

{file_list}

按标准审查维度逐文件审查，给出评分和修改建议。"""
        return self.reviewer.run(task)

    def _run_tester(self, files: dict[str, str]) -> str:
        file_list = "\n".join(
            f"### 文件: {path}\n```python\n{content[:3000]}\n```\n"
            for path, content in files.items()
        )
        task = f"""请为以下 {len(files)} 个源文件生成测试代码：

{file_list}

为每个文件生成对应的单元测试，覆盖正常路径和边界条件。"""
        return self.tester.run(task)

    def _parse_files(self, text: str) -> dict[str, str]:
        files = {}
        pattern = r"###\s*FILE:\s*([^\n]+)\n```(?:\w+)?\n(.*?)```"
        for match in re.finditer(pattern, text, re.DOTALL):
            path = match.group(1).strip()
            content = match.group(2)
            files[path] = content
        return files

    def _save_files(self, files: dict[str, str]):
        os.makedirs(self.output_dir, exist_ok=True)
        for path, content in files.items():
            full_path = os.path.join(self.output_dir, path)
            file_tools.save_file(full_path, content)
            print(f"  [SAVED] {full_path}")

    def run_with_long_context(
        self,
        requirements: str,
        source_dir: str | None = None,
    ) -> PipelineResult:
        if source_dir and os.path.isdir(source_dir):
            files = file_tools.load_files(source_dir)
            analysis = code_analyzer.analyze_structure(files)
            requirements = (
                f"## 现有项目分析\n"
                f"- 文件数: {analysis['total_files']}\n"
                f"- 总行数: {analysis['total_lines']:,}\n"
                f"- 语言: {analysis['languages']}\n\n"
                f"## 任务需求\n{requirements}"
            )
            self.context.store_artifact("existing_code", str(files[:5]))
        return self.run_full_pipeline(requirements)
