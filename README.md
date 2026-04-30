# 从 0 构建一个 AI Agent（学习向）

这个仓库用来**循序渐进**实现一个最小可用的 AI Agent：从“能跑起来”开始，逐步加入记忆、工具调用、规划与评测等能力。每一步都保持可运行、可测试、可理解。

## 目标与原则

- **目标**：亲手实现一个可扩展的 Agent 框架（CLI 形式），理解每个组件在做什么、为什么这样设计。
- **原则**：
  - 先做 **MVP（最小可运行）**，再迭代增强
  - 每次只增加一个清晰能力点（可回滚、可对比）
  - 代码结构优先服务学习：**模块边界清晰、日志可读、易调试**

## 你将会做出来什么

最终形态（逐步达成）：

- 一个命令行程序：输入问题 → Agent 选择动作（思考/调用工具/读写记忆）→ 输出答案
- 支持可插拔工具（例如：本地文件读写、HTTP 请求、Shell 命令、网页抓取等——按学习进度逐个加入）
- 支持短期/长期记忆（先内存，后落盘）
- 支持简单的“计划-执行”循环
- 有最基本的评测脚本，能看出每次迭代是否变强/变稳

## 开始之前（环境要求）

- OS：Linux / macOS / WSL 均可
- Python：建议 **3.11+**

检查版本：

```bash
python3 --version
```

## 第 0 步：初始化项目（本仓库目前是空的）

在仓库根目录执行：

```bash
# 1) 创建虚拟环境
python3 -m venv .venv

# 2) 激活虚拟环境（bash/zsh）
source .venv/bin/activate

# 3) 升级打包工具
python -m pip install -U pip setuptools wheel
```

> 后续我们会补齐 `pyproject.toml`/`requirements.txt`、测试框架与格式化工具。

## 第 1 个里程碑：跑通一个“最小 Agent”

这一里程碑的产出（接下来一步步实现）：

- `agent/`：核心包
- `agent/main.py`：CLI 入口（例如 `python -m agent "你好"`）
- `agent/llm/`：一个最简 LLM 接口（使用 OpenAI 兼容 Chat Completions）
- `agent/core/`：最小对话循环（把用户输入交给 LLM，返回文本）

你可以把它理解为：先搭“骨架”，再慢慢加“器官”。

## 推荐的迭代路线（按顺序做）

每一步都保持“可运行 + 可验证”。

### Iteration A：项目骨架 + 真实 LLM（OpenAI 兼容接口）

学习重点：
- 统一 LLM 接口（`generate(messages) -> text`）
- 配置管理（环境变量、配置文件）
- 基本重试与超时

本仓库目前已提供一个 **OpenAI 兼容 Chat Completions** 的最小实现（用于 ECNU 接口等）。

用法示例（推荐用 `.env` 放 key，避免写进命令历史）：

```bash
# 1) 复制模板并填写
cp .env.example .env

# 2) 编辑 .env，把 ECNU_API_KEY 改成你自己的 key
#    （.env 已在 .gitignore 里，不会被提交）

python3 -m agent "你好，介绍下你自己"
```

### Iteration C：工具调用（Tool Use / Function Calling）

学习重点：
- 工具定义（name/description/schema）
- 工具路由（根据模型输出选择工具并执行）
- 工具结果回传给模型（形成“思考-行动-观察”循环）

先从最简单的工具开始：
- `get_time()`
- `calc(expression)`
- `read_file(path)`（后续注意安全边界）

### Iteration D：记忆（短期 + 落盘）

学习重点：
- 对话历史管理（窗口裁剪、摘要）
- 向量记忆（可以先不做 embedding；先做“关键词检索/标签索引”版本）
- 持久化存储（JSONL/SQLite）

### Iteration E：规划（Plan → Execute）

学习重点：
- 把复杂问题拆成子任务
- 执行队列、失败回退、停止条件

### Iteration F：评测与回归

学习重点：
- 固定一组任务集（输入/期望行为）
- 记录每次迭代的结果与成本（tokens/time）
- 自动回归：别让新功能把旧能力弄坏

## 约定的目录结构（我们将逐步创建）

```text
agent/
  __init__.py
  __main__.py          # python -m agent ...
  main.py              # CLI
  core/
    agent.py           # 主循环（调用 LLM、工具、记忆）
    messages.py        # 消息结构
  llm/
    base.py            # LLM 接口
    fake.py            # FakeLLM（第一个可运行版本）
  tools/
    base.py            # Tool 接口
    registry.py        # 工具注册与调度
  memory/
    base.py
    in_memory.py
configs/
  default.yaml
tests/
  test_smoke.py
```

## 我该如何继续（下一条你可以直接回复我什么）

为了马上开始写代码，你可以直接对我说其中一种：

- **“开始 Iteration A”**：我会创建项目骨架、FakeLLM、最小 CLI，并确保能运行。
- **“我想用某个模型作为真实 LLM”**：告诉我你想用的提供方（例如 OpenAI / 兼容 OpenAI 的本地服务 / Ollama 等），我会按你的环境写接入层与配置方式。
- **“我希望先做工具调用”**：我会先用 FakeLLM 模拟工具选择，再逐步切到真实 function calling。

如果你不确定选哪个：建议从 **Iteration A** 开始，最快看到成果，也最适合学习架构。

