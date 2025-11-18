"""命令行接口"""

import json
from pathlib import Path

import click
from rich.console import Console

from codegen.agents.architect import ArchitectAgent
from codegen.agents.codegen import CodeGenAgent
from codegen.agents.context import ContextAgent
from codegen.agents.doc2blueprint import Doc2BlueprintAgent
from codegen.agents.integration import IntegrationAgent
from codegen.config import config
from codegen.models.blueprint import Blueprint
from codegen.orchestrator.task_orchestrator import TaskOrchestrator
from codegen.utils.llm_client import LLMClient
from codegen.utils.llm_logger import init_logger, close_logger

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """Multi-Agent 代码生成系统

    一个基于多智能体架构的智能代码生成工具，能够将项目需求文档自动转换为可执行代码。
    """
    pass


@cli.command()
@click.argument("markdown_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-o",
    "--output",
    type=click.Path(path_type=Path),
    help="Blueprint JSON 输出路径",
)
def doc2blueprint(markdown_file: Path, output: Path | None) -> None:
    """将项目方案文档（Markdown）转换为 Blueprint JSON

    MARKDOWN_FILE: 项目方案文档路径
    """
    console.print("\n[bold cyan]Doc2Blueprint - 文档转 Blueprint[/bold cyan]\n")

    try:
        # 确保输出目录存在
        config.ensure_output_dirs()

        # 初始化 LLM 客户端（使用 Doc2Blueprint Agent 专属配置）
        llm_client = LLMClient.from_agent_config("doc2blueprint")
        console.print(
            f"[cyan]初始化 Doc2Blueprint Agent "
            f"(提供商: {llm_client.provider}, 模型: {llm_client.model})[/cyan]"
        )

        # 初始化 Agent
        doc2blueprint_agent = Doc2BlueprintAgent(llm_client)

        # 转换
        console.print(f"[cyan]解析文档: {markdown_file}[/cyan]")
        blueprint = doc2blueprint_agent.convert(markdown_file)

        # 保存
        output_path = output or config.BLUEPRINT_OUTPUT
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(blueprint.model_dump(), f, indent=2, ensure_ascii=False)

        console.print(f"\n[green]✓ Blueprint 已生成: {output_path}[/green]")
        console.print(f"\n项目名称: {blueprint.project.display_name}")
        console.print(f"模块数量: {len(blueprint.modules)}")
        console.print(f"API 数量: {len(blueprint.apis)}")
        console.print(f"实体数量: {len(blueprint.entities)}")

    except Exception as e:
        console.print(f"\n[red]✗ 错误: {str(e)}[/red]")
        raise click.Abort()


@cli.command()
@click.argument("blueprint_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-t",
    "--target",
    type=click.Path(path_type=Path),
    help="目标项目目录",
)
def generate(blueprint_file: Path, target: Path | None) -> None:
    """基于 Blueprint 生成代码

    BLUEPRINT_FILE: Blueprint JSON 文件路径
    """
    console.print("\n[bold cyan]代码生成 - 基于 Blueprint[/bold cyan]\n")

    # 初始化日志记录器
    logger = None
    if config.ENABLE_LLM_LOGGING:
        log_dir = Path(config.LOG_DIR)
        logger = init_logger(log_dir=log_dir, enabled=True)
        console.print(f"[dim]日志记录已启用: {log_dir}[/dim]\n")

    try:
        # 读取 Blueprint
        console.print(f"[cyan]读取 Blueprint: {blueprint_file}[/cyan]")
        with open(blueprint_file, "r", encoding="utf-8") as f:
            blueprint_data = json.load(f)
        blueprint = Blueprint(**blueprint_data)

        # 确定目标目录
        target_dir = target or config.PROJECT_ROOT
        target_dir.mkdir(parents=True, exist_ok=True)

        console.print(f"[cyan]目标目录: {target_dir}[/cyan]")
        console.print(f"[cyan]项目: {blueprint.project.display_name}[/cyan]\n")

        # 初始化各个 Agent 的 LLM 客户端
        console.print("[cyan]初始化 Multi-Agent 系统...[/cyan]")
        architect_llm = LLMClient.from_agent_config("architect")
        codegen_llm = LLMClient.from_agent_config("codegen")

        console.print(
            f"  Architect Agent: {architect_llm.provider} / {architect_llm.model} "
            f"(temp: {architect_llm.default_temperature})"
        )
        console.print(
            f"  CodeGen Agent: {codegen_llm.provider} / {codegen_llm.model} "
            f"(temp: {codegen_llm.default_temperature})\n"
        )

        # 初始化各个 Agent
        context_agent = ContextAgent(blueprint, target_dir)
        architect_agent = ArchitectAgent(architect_llm, context_agent)
        codegen_agent = CodeGenAgent(codegen_llm, context_agent)
        integration_agent = IntegrationAgent(context_agent)

        # 初始化 Orchestrator（传递 LLM 客户端用于生成 README）
        orchestrator = TaskOrchestrator(
            architect_agent, codegen_agent, integration_agent, context_agent, codegen_llm
        )

        # 执行代码生成
        results = orchestrator.execute()

        # 显示最终状态
        if results["failed"]:
            console.print("\n[yellow]⚠ 部分任务执行失败，请检查错误信息[/yellow]")
        else:
            console.print("\n[green]✓ 所有任务执行成功！[/green]")

        # 记录会话摘要
        if logger:
            logger.log_session_summary({
                "blueprint_file": str(blueprint_file),
                "target_dir": str(target_dir),
                "total_tasks": len(results['success']) + len(results['failed']),
                "success_tasks": len(results['success']),
                "failed_tasks": len(results['failed']),
            })
            log_files = logger.get_log_files()
            console.print(f"\n[dim]日志已保存:[/dim]")
            console.print(f"  [dim]JSON: {log_files['json_log']}[/dim]")
            console.print(f"  [dim]文本: {log_files['text_log']}[/dim]")

    except Exception as e:
        console.print(f"\n[red]✗ 错误: {str(e)}[/red]")
        import traceback

        traceback.print_exc()
        raise click.Abort()
    finally:
        # 关闭日志记录器
        if logger:
            close_logger()


@cli.command()
@click.argument("markdown_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-t",
    "--target",
    type=click.Path(path_type=Path),
    help="目标项目目录",
)
@click.option(
    "-b",
    "--blueprint-output",
    type=click.Path(path_type=Path),
    help="Blueprint JSON 输出路径",
)
def run(markdown_file: Path, target: Path | None, blueprint_output: Path | None) -> None:
    """完整流程：从 Markdown 到代码生成（一键执行）

    MARKDOWN_FILE: 项目方案文档路径
    """
    console.print("\n[bold cyan]Multi-Agent 代码生成系统 - 完整流程[/bold cyan]\n")

    # 初始化日志记录器
    logger = None
    if config.ENABLE_LLM_LOGGING:
        log_dir = Path(config.LOG_DIR)
        logger = init_logger(log_dir=log_dir, enabled=True)
        console.print(f"[dim]日志记录已启用: {log_dir}[/dim]\n")

    try:
        # 确保输出目录存在
        config.ensure_output_dirs()

        # 步骤 1: Doc2Blueprint
        console.print("[bold]阶段 1: Doc2Blueprint[/bold]")
        console.print("=" * 60)

        # 初始化 LLM 客户端（使用 Doc2Blueprint Agent 专属配置）
        doc2blueprint_llm = LLMClient.from_agent_config("doc2blueprint")
        console.print(
            f"[cyan]Doc2Blueprint Agent: {doc2blueprint_llm.provider} / {doc2blueprint_llm.model} "
            f"(temp: {doc2blueprint_llm.default_temperature})[/cyan]"
        )

        # 转换文档为 Blueprint
        doc2blueprint_agent = Doc2BlueprintAgent(doc2blueprint_llm)
        console.print(f"[cyan]解析文档: {markdown_file}[/cyan]")
        blueprint = doc2blueprint_agent.convert(markdown_file)

        # 保存 Blueprint
        blueprint_path = blueprint_output or config.BLUEPRINT_OUTPUT
        blueprint_path.parent.mkdir(parents=True, exist_ok=True)

        with open(blueprint_path, "w", encoding="utf-8") as f:
            json.dump(blueprint.model_dump(), f, indent=2, ensure_ascii=False)

        console.print(f"[green]✓ Blueprint 已生成: {blueprint_path}[/green]")
        console.print(f"  项目: {blueprint.project.display_name}")
        console.print(f"  模块: {len(blueprint.modules)} 个")
        console.print(f"  API: {len(blueprint.apis)} 个")
        console.print(f"  实体: {len(blueprint.entities)} 个\n")

        # 步骤 2: 代码生成
        console.print("[bold]阶段 2: Multi-Agent 代码生成[/bold]")
        console.print("=" * 60)

        # 确定目标目录
        target_dir = target or config.PROJECT_ROOT
        target_dir.mkdir(parents=True, exist_ok=True)
        console.print(f"[cyan]目标目录: {target_dir}[/cyan]")

        # 初始化各个 Agent 的 LLM 客户端
        architect_llm = LLMClient.from_agent_config("architect")
        codegen_llm = LLMClient.from_agent_config("codegen")

        console.print(
            f"  Architect Agent: {architect_llm.provider} / {architect_llm.model} "
            f"(temp: {architect_llm.default_temperature})"
        )
        console.print(
            f"  CodeGen Agent: {codegen_llm.provider} / {codegen_llm.model} "
            f"(temp: {codegen_llm.default_temperature})\n"
        )

        # 初始化各个 Agent
        context_agent = ContextAgent(blueprint, target_dir)
        architect_agent = ArchitectAgent(architect_llm, context_agent)
        codegen_agent = CodeGenAgent(codegen_llm, context_agent)
        integration_agent = IntegrationAgent(context_agent)

        # 初始化 Orchestrator（传递 LLM 客户端用于生成 README）
        orchestrator = TaskOrchestrator(
            architect_agent, codegen_agent, integration_agent, context_agent, codegen_llm
        )

        # 执行代码生成
        results = orchestrator.execute()

        # 显示最终结果
        console.print("\n" + "=" * 60)
        console.print("[bold cyan]完整流程执行完毕[/bold cyan]")

        if results["failed"]:
            console.print("[yellow]⚠ 部分任务执行失败，请检查错误信息[/yellow]")
        else:
            console.print("[green]✓ 所有任务执行成功！[/green]")

        console.print(f"\nBlueprint: {blueprint_path}")
        console.print(f"代码目录: {target_dir}")

        # 记录会话摘要
        if logger:
            logger.log_session_summary({
                "markdown_file": str(markdown_file),
                "blueprint_path": str(blueprint_path),
                "target_dir": str(target_dir),
                "total_tasks": len(results['success']) + len(results['failed']),
                "success_tasks": len(results['success']),
                "failed_tasks": len(results['failed']),
            })
            log_files = logger.get_log_files()
            console.print(f"\n[dim]日志已保存:[/dim]")
            console.print(f"  [dim]JSON: {log_files['json_log']}[/dim]")
            console.print(f"  [dim]文本: {log_files['text_log']}[/dim]")

    except Exception as e:
        console.print(f"\n[red]✗ 错误: {str(e)}[/red]")
        import traceback

        traceback.print_exc()
        raise click.Abort()
    finally:
        # 关闭日志记录器
        if logger:
            close_logger()


@cli.command()
@click.argument("blueprint_file", type=click.Path(exists=True, path_type=Path))
def info(blueprint_file: Path) -> None:
    """显示 Blueprint 信息

    BLUEPRINT_FILE: Blueprint JSON 文件路径
    """
    try:
        # 读取 Blueprint
        with open(blueprint_file, "r", encoding="utf-8") as f:
            blueprint_data = json.load(f)
        blueprint = Blueprint(**blueprint_data)

        # 显示信息
        console.print("\n[bold cyan]Blueprint 信息[/bold cyan]\n")
        console.print(f"[bold]项目:[/bold] {blueprint.project.display_name}")
        console.print(f"[bold]名称:[/bold] {blueprint.project.name}")
        console.print(f"[bold]语言:[/bold] {blueprint.project.language}")
        console.print(f"[bold]框架:[/bold] {blueprint.project.framework}")

        if blueprint.project.description:
            console.print(f"[bold]描述:[/bold] {blueprint.project.description}")

        console.print(f"\n[bold]模块 ({len(blueprint.modules)}):[/bold]")
        for module in blueprint.modules:
            console.print(f"  • {module.name}: {module.description}")

        console.print(f"\n[bold]API ({len(blueprint.apis)}):[/bold]")
        for api in blueprint.apis:
            console.print(f"  • {api.method} {api.path}")
            console.print(f"    名称: {api.name}")
            console.print(f"    模块: {api.module}")

        console.print(f"\n[bold]实体 ({len(blueprint.entities)}):[/bold]")
        for entity in blueprint.entities:
            console.print(f"  • {entity.name} ({len(entity.fields)} 个字段)")

        console.print(f"\n[bold]技术规范:[/bold]")
        console.print(f"  • API 风格: {blueprint.conventions.api_style}")
        console.print(f"  • 错误包装: {blueprint.conventions.error_wrapper}")
        console.print(f"  • 日志格式: {blueprint.conventions.logging}")
        console.print(f"  • 测试框架: {blueprint.conventions.test_framework}")

    except Exception as e:
        console.print(f"\n[red]✗ 错误: {str(e)}[/red]")
        raise click.Abort()


if __name__ == "__main__":
    cli()

