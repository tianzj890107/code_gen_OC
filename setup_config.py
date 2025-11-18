#!/usr/bin/env python
"""配置向导 - 帮助用户创建 .env 文件"""

from pathlib import Path

from rich.console import Console
from rich.prompt import Confirm, Prompt

console = Console()


def main() -> None:
    """运行配置向导"""

    console.print("\n[bold cyan]Multi-Agent 代码生成系统 - 配置向导[/bold cyan]\n")

    # 检查是否已存在 .env 文件
    env_file = Path(".env")
    if env_file.exists():
        console.print("[yellow].env 文件已存在[/yellow]")
        if not Confirm.ask("是否要覆盖现有配置？", default=False):
            console.print("[red]已取消配置[/red]")
            return

    console.print("本向导将帮助您创建 .env 配置文件\n")

    # 1. 选择 LLM 提供商
    console.print("[bold]1. 选择 LLM 提供商[/bold]")
    console.print("  [1] OpenAI (GPT-4, GPT-3.5 等)")
    console.print("  [2] Anthropic (Claude 3 等)")
    console.print("  [3] 两者都配置（推荐）")

    provider_choice = Prompt.ask(
        "请选择", choices=["1", "2", "3"], default="3"
    )

    use_openai = provider_choice in ["1", "3"]
    use_anthropic = provider_choice in ["2", "3"]

    # 默认提供商
    if provider_choice == "1":
        default_provider = "openai"
    elif provider_choice == "2":
        default_provider = "anthropic"
    else:
        console.print("\n选择默认提供商:")
        console.print("  [1] OpenAI")
        console.print("  [2] Anthropic")
        default_choice = Prompt.ask("请选择", choices=["1", "2"], default="1")
        default_provider = "openai" if default_choice == "1" else "anthropic"

    # 2. API Keys
    console.print("\n[bold]2. 配置 API Keys[/bold]")

    openai_key = ""
    if use_openai:
        openai_key = Prompt.ask(
            "请输入 OpenAI API Key (sk-...)",
            default="",
        )

    anthropic_key = ""
    if use_anthropic:
        anthropic_key = Prompt.ask(
            "请输入 Anthropic API Key (sk-ant-...)",
            default="",
        )

    # 3. 模型选择
    console.print("\n[bold]3. 选择模型[/bold]")

    openai_model = "gpt-4-turbo-preview"
    if use_openai:
        console.print("OpenAI 模型:")
        console.print("  [1] gpt-4-turbo-preview (推荐)")
        console.print("  [2] gpt-4")
        console.print("  [3] gpt-3.5-turbo-16k (更便宜)")
        model_choice = Prompt.ask("请选择", choices=["1", "2", "3"], default="1")
        models = {
            "1": "gpt-4-turbo-preview",
            "2": "gpt-4",
            "3": "gpt-3.5-turbo-16k",
        }
        openai_model = models[model_choice]

    anthropic_model = "claude-3-5-sonnet-20241022"
    if use_anthropic:
        console.print("Anthropic 模型:")
        console.print("  [1] claude-3-5-sonnet-20241022 (推荐)")
        console.print("  [2] claude-3-opus-20240229 (最强)")
        console.print("  [3] claude-3-haiku-20240307 (最快)")
        model_choice = Prompt.ask("请选择", choices=["1", "2", "3"], default="1")
        models = {
            "1": "claude-3-5-sonnet-20241022",
            "2": "claude-3-opus-20240229",
            "3": "claude-3-haiku-20240307",
        }
        anthropic_model = models[model_choice]

    # 4. 参数配置
    console.print("\n[bold]4. 默认参数[/bold]")

    temperature = Prompt.ask(
        "默认温度 (0.0-1.0, 代码生成建议 0.2-0.3)",
        default="0.7",
    )

    max_tokens = Prompt.ask(
        "默认 Max Tokens",
        default="4000",
    )

    # 5. Agent 专属配置
    console.print("\n[bold]5. Agent 专属配置（可选）[/bold]")
    configure_agents = Confirm.ask(
        "是否要为不同 Agent 配置不同的模型？", default=False
    )

    agent_configs = {}
    if configure_agents:
        console.print("\n推荐配置:")
        console.print("  - Doc2Blueprint: 需要准确理解，建议温度 0.3")
        console.print("  - Architect: 需要逻辑推理，建议温度 0.3-0.4")
        console.print("  - CodeGen: 需要精确输出，建议温度 0.2")

        for agent_name in ["DOC2BLUEPRINT", "ARCHITECT", "CODEGEN"]:
            if Confirm.ask(f"\n配置 {agent_name} Agent？", default=False):
                agent_configs[agent_name] = {}

                # 提供商
                if use_openai and use_anthropic:
                    console.print("  [1] OpenAI")
                    console.print("  [2] Anthropic")
                    provider_choice = Prompt.ask(
                        "选择提供商", choices=["1", "2"], default="1"
                    )
                    agent_configs[agent_name]["PROVIDER"] = (
                        "openai" if provider_choice == "1" else "anthropic"
                    )

                # 温度
                temp = Prompt.ask(
                    f"  {agent_name} 温度", default="0.3"
                )
                agent_configs[agent_name]["TEMPERATURE"] = temp

    # 生成 .env 文件内容
    content = [
        "# ========================================",
        "# Multi-Agent 代码生成系统 - 配置文件",
        "# 由配置向导自动生成",
        "# ========================================",
        "",
        "# ========== 基础 LLM 配置 ==========",
        f"LLM_PROVIDER={default_provider}",
        "",
    ]

    if use_openai:
        content.extend([
            f"OPENAI_API_KEY={openai_key}",
            f"OPENAI_MODEL={openai_model}",
        ])

    if use_anthropic:
        content.extend([
            f"ANTHROPIC_API_KEY={anthropic_key}",
            f"ANTHROPIC_MODEL={anthropic_model}",
        ])

    content.extend([
        "",
        "# ========== 默认参数 ==========",
        f"DEFAULT_TEMPERATURE={temperature}",
        f"DEFAULT_MAX_TOKENS={max_tokens}",
        "",
    ])

    # Agent 配置
    if agent_configs:
        content.append("# ========== Agent 专属配置 ==========")
        for agent_name, agent_config in agent_configs.items():
            content.append(f"# {agent_name} Agent")
            for key, value in agent_config.items():
                content.append(f"{agent_name}_{key}={value}")
            content.append("")

    # 路径配置
    content.extend([
        "# ========== 项目路径配置 ==========",
        "PROJECT_ROOT=./workspace",
        "BLUEPRINT_OUTPUT=./output/blueprint.json",
        "",
    ])

    # 写入文件
    with open(env_file, "w", encoding="utf-8") as f:
        f.write("\n".join(content))

    console.print("\n[green]✓ 配置文件已创建: .env[/green]")
    console.print("\n[bold cyan]下一步:[/bold cyan]")
    console.print("  1. 检查 .env 文件确认配置正确")
    console.print("  2. 运行示例: python -m codegen.cli run examples/project_plan.md")
    console.print("  3. 查看配置: python examples/show_config.py")
    console.print("  4. 详细说明: 阅读 CONFIG_GUIDE.md\n")


if __name__ == "__main__":
    main()

