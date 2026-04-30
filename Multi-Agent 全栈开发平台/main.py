import os
import sys
import argparse

from agents.orchestrator import Orchestrator
from core.token_tracker import token_tracker
from config.settings import settings


REQUIREMENTS_EXAMPLE = """构建一个在线图书管理系统，包含以下功能：

1. 用户注册/登录（JWT 认证）
2. 图书的增删改查（CRUD）
3. 图书分类管理
4. 借阅与归还
5. 搜索（支持模糊搜索书名、作者）

技术栈要求：
- 后端：Python FastAPI + SQLAlchemy + SQLite
- 前端：HTML + CSS + vanilla JavaScript（SPA 风格）
- 数据库表：users, books, categories, borrow_records
- 所有 API 返回 JSON 格式统一结构 {"code": 0, "data": ..., "message": "ok"}
"""


def main():
    parser = argparse.ArgumentParser(
        description="MiMo Multi-Agent 全栈开发平台",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py "构建一个待办事项应用"  --output ./myapp
  python main.py --interactive
  python main.py --source ./existing_project "添加用户认证功能"
        """,
    )
    parser.add_argument(
        "requirements", nargs="?", default=None,
        help="项目需求描述",
    )
    parser.add_argument(
        "--output", "-o", default="./generated",
        help="代码输出目录 (默认: ./generated)",
    )
    parser.add_argument(
        "--source", "-s", default=None,
        help="现有项目源码目录（用于分析）",
    )
    parser.add_argument(
        "--interactive", "-i", action="store_true",
        help="交互式模式",
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="使用示例需求运行演示",
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true",
        help="静默模式，减少输出",
    )

    args = parser.parse_args()

    if args.quiet:
        settings.verbose = False

    if not settings.api_key:
        print("[ERROR] 请设置环境变量 MIMO_API_KEY")
        print("   export MIMO_API_KEY=your-api-key")
        print("   或创建 .env 文件设置 MIMO_API_KEY")
        sys.exit(1)

    orchestrator = Orchestrator()
    orchestrator.output_dir = os.path.abspath(args.output)

    if args.interactive:
        run_interactive(orchestrator)
        return

    if args.demo:
        print(">>> 运行演示模式...\n")
        print(f"需求:\n{REQUIREMENTS_EXAMPLE}\n")
        result = orchestrator.run_full_pipeline(REQUIREMENTS_EXAMPLE)
        print_result(result)
        return

    requirements = args.requirements
    if not requirements:
        print("请输入项目需求（输入 END 结束）:")
        lines = []
        while True:
            try:
                line = input()
                if line.strip() == "END":
                    break
                lines.append(line)
            except EOFError:
                break
        requirements = "\n".join(lines)

    if not requirements.strip():
        print("[ERROR] 需求不能为空")
        sys.exit(1)

    if args.source:
        result = orchestrator.run_with_long_context(requirements, args.source)
    else:
        result = orchestrator.run_full_pipeline(requirements)

    print_result(result)


def run_interactive(orchestrator: Orchestrator):
    print("=" * 60)
    print("  MiMo Multi-Agent 交互式模式")
    print("  输入 'quit' 退出, 'reset' 重置上下文")
    print("=" * 60)

    while True:
        try:
            req = input("\n需求: ").strip()
        except EOFError:
            break

        if req.lower() == "quit":
            break
        if req.lower() == "reset":
            token_tracker.reset()
            orchestrator = Orchestrator()
            print("[INFO] 上下文已重置")
            continue

        result = orchestrator.run_full_pipeline(req)
        print_result(result)


def print_result(result):
    print(f"\n{'='*60}")
    print(f"  执行结果")
    print(f"{'='*60}")
    print(f"  状态: {'[OK] 成功' if result.success else '[FAIL] 失败'}")
    print(f"  耗时: {result.duration_seconds:.1f}s")
    print(f"  Token: {result.total_tokens:,}")
    if result.generated_files:
        print(f"  文件: {len(result.generated_files)} 个")
    if result.errors:
        for e in result.errors:
            print(f"  错误: {e}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
