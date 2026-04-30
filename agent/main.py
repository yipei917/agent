import argparse
import os
import sys
from pathlib import Path

from agent.core.agent import Agent
from agent.llm.openai_compat import OpenAICompatConfig, OpenAICompatLLM


def load_dotenv(dotenv_path: Path) -> None:
    """
    超轻量 .env 加载器（无三方依赖）：
    - 支持 KEY=VALUE
    - 支持单/双引号包裹 value
    - 忽略空行与以 # 开头的注释
    - 不覆盖已存在的环境变量
    """

    if not dotenv_path.exists() or not dotenv_path.is_file():
        return

    try:
        text = dotenv_path.read_text(encoding="utf-8")
    except Exception:
        return

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue

        if (len(value) >= 2) and (
            (value[0] == value[-1] == '"') or (value[0] == value[-1] == "'")
        ):
            value = value[1:-1]

        os.environ.setdefault(key, value)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="agent", description="学习向最小 AI Agent")
    p.add_argument("prompt", nargs="?", help="一次性提问内容；省略则进入交互模式")
    p.add_argument("--verbose", action="store_true", help="输出调试信息")
    p.add_argument(
        "--base-url",
        default=os.environ.get("ECNU_BASE_URL", ""),
        help="OpenAI 兼容 base url（也可用环境变量 ECNU_BASE_URL）",
    )
    p.add_argument(
        "--model",
        default=os.environ.get("ECNU_MODEL", ""),
        help="模型名（也可用环境变量 ECNU_MODEL）",
    )
    p.add_argument(
        "--timeout",
        type=float,
        default=float(os.environ.get("ECNU_TIMEOUT_S", "60")),
        help="请求超时秒数（也可用环境变量 ECNU_TIMEOUT_S）",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    load_dotenv(Path.cwd() / ".env")
    args = build_parser().parse_args(argv)

    api_key = os.environ.get("ECNU_API_KEY", "")
    if not api_key:
        sys.stderr.write(
            "缺少 ECNU_API_KEY。请在项目根目录创建 .env（可从 .env.example 复制）并填写 ECNU_API_KEY。\n"
        )
        return 2
    if not args.base_url:
        sys.stderr.write("缺少 --base-url 或环境变量 ECNU_BASE_URL\n")
        return 2
    if not args.model:
        sys.stderr.write("缺少 --model 或环境变量 ECNU_MODEL\n")
        return 2

    llm = OpenAICompatLLM(
        OpenAICompatConfig(
            base_url=args.base_url,
            api_key=api_key,
            model=args.model,
            timeout_s=args.timeout,
        )
    )

    agent = Agent(llm=llm, verbose=args.verbose)

    if args.prompt is not None:
        print(agent.run_once(args.prompt))
        return 0

    # 交互模式：Ctrl-D / Ctrl-C 退出
    try:
        while True:
            user_text = input("> ").strip()
            if not user_text:
                continue
            print(agent.run_once(user_text))
    except (EOFError, KeyboardInterrupt):
        sys.stderr.write("\nbye\n")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

