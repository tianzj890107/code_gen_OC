"""查看当前配置的示例脚本"""

import sys
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from codegen.config import config
from codegen.utils.llm_client import LLMClient
from rich.console import Console
from rich.table import Table

console = Console()


def main() -> None:
    """显示当前配置"""

    console.print("\n[bold cyan]Multi-Agent 代码生成系统 - 当前配置[/bold cyan]\n")

    # 基础配置
    console.print("[bold]基础 LLM 配置:[/bold]")
    console.print(f"  提供商: {config.LLM_PROVIDER}")
    console.print(f"  OpenAI 模型: {config.OPENAI_MODEL}")
    console.print(f"  Anthropic 模型: {config.ANTHROPIC_MODEL}")
    console.print(f"  默认温度: {config.DEFAULT_TEMPERATURE}")
    console.print(f"  默认 Max Tokens: {config.DEFAULT_MAX_TOKENS}\n")

    # API Keys 状态
    console.print("[bold]API Keys 状态:[/bold]")
    console.print(
        f"  OpenAI: {'✓ 已配置' if config.OPENAI_API_KEY else '✗ 未配置'}"
    )
    console.print(
        f"  Anthropic: {'✓ 已配置' if config.ANTHROPIC_API_KEY else '✗ 未配置'}\n"
    )

    # Agent 配置表格
    table = Table(title="Agent 配置详情", show_header=True, header_style="bold magenta")
    table.add_column("Agent", style="cyan", width=20)
    table.add_column("提供商", style="green", width=12)
    table.add_column("模型", style="yellow", width=30)
    table.add_column("温度", style="blue", width=8)
    table.add_column("Max Tokens", style="magenta", width=12)

    # 获取各 Agent 的配置
    agents = ["doc2blueprint", "architect", "codegen"]

    for agent_name in agents:
        try:
            client = LLMClient.from_agent_config(agent_name)
            table.add_row(
                agent_name.replace("_", " ").title(),
                client.provider,
                client.model,
                str(client.default_temperature),
                str(client.default_max_tokens),
            )
        except Exception as e:
            table.add_row(
                agent_name.replace("_", " ").title(),
                "[red]错误[/red]",
                str(e)[:30],
                "-",
                "-",
            )

    console.print(table)

    # 路径配置
    console.print("\n[bold]路径配置:[/bold]")
    console.print(f"  项目根目录: {config.PROJECT_ROOT}")
    console.print(f"  Blueprint 输出: {config.BLUEPRINT_OUTPUT}\n")

    # 配置建议
    console.print("[bold yellow]配置建议:[/bold yellow]")

    if not config.OPENAI_API_KEY and not config.ANTHROPIC_API_KEY:
        console.print("  [red]⚠ 警告: 未配置任何 API Key[/red]")
        console.print("  请在 .env 文件中配置至少一个 API Key\n")

    if config.DEFAULT_TEMPERATURE > 0.7:
        console.print(
            f"  [yellow]提示: 当前温度 {config.DEFAULT_TEMPERATURE} 较高，"
            "可能导致输出不稳定[/yellow]"
        )
        console.print("  建议代码生成使用 0.2-0.3 的温度值\n")

    # 显示如何修改配置
    console.print("[bold cyan]如何修改配置:[/bold cyan]")
    console.print("  1. 编辑项目根目录下的 .env 文件")
    console.print("  2. 参考 CONFIG_GUIDE.md 了解所有配置选项")
    console.print("  3. 参考 .env.template 查看配置模板\n")


if __name__ == "__main__":
    main()

