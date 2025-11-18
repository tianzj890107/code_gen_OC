"""Task Orchestrator - 任务编排和调度"""

from pathlib import Path
from typing import Dict, List, Set

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from codegen.agents.architect import ArchitectAgent
from codegen.agents.codegen import CodeGenAgent
from codegen.agents.consistency_check import ConsistencyCheckAgent
from codegen.agents.context import ContextAgent
from codegen.agents.entrypoint import EntryPointAgent
from codegen.agents.integration import IntegrationAgent
from codegen.agents.readme_generator import ReadmeGenerator
from codegen.context.project_context import ProjectContext
from codegen.models.blueprint import IntegrationResult, Plan, Task
from codegen.utils.llm_client import LLMClient


class TaskOrchestrator:
    """Task Orchestrator - 负责任务编排和调度"""

    def __init__(
        self,
        architect_agent: ArchitectAgent,
        codegen_agent: CodeGenAgent,
        integration_agent: IntegrationAgent,
        context_agent: ContextAgent,
        llm_client: LLMClient = None,
    ):
        """初始化 Task Orchestrator

        Args:
            architect_agent: 架构规划 Agent
            codegen_agent: 代码生成 Agent
            integration_agent: 集成校验 Agent
            context_agent: 上下文管理 Agent
            llm_client: LLM 客户端（用于生成 README）
        """
        self.architect_agent = architect_agent
        self.codegen_agent = codegen_agent
        self.integration_agent = integration_agent
        self.context_agent = context_agent
        self.llm_client = llm_client
        self.console = Console()
        
        # ProjectContext: 项目级上下文中心
        self.project_context = ProjectContext()
        
        # 将 ProjectContext 注入到 CodeGenAgent
        self.codegen_agent.set_project_context(self.project_context)
        
        # EntryPoint Agent (不再使用 Plan Lock 机制)
        if llm_client:
            self.entrypoint_agent = EntryPointAgent(llm_client)
        else:
            self.entrypoint_agent = None

    def execute(self) -> Dict[str, List[IntegrationResult]]:
        """执行完整的代码生成流程

        Returns:
            执行结果字典
        """
        results: Dict[str, List[IntegrationResult]] = {
            "success": [],
            "failed": [],
        }

        # 0. 生成应用入口骨架（不再锁定文件）
        if self.entrypoint_agent:
            self.console.print("\n[bold cyan]步骤 0: 生成应用入口骨架[/bold cyan]")
            try:
                skeleton_files = self.entrypoint_agent.generate_skeleton(
                    self.context_agent.blueprint,
                    self.context_agent.project_root
                )
                
                # ✅ 将骨架文件内容更新到 ProjectContext
                for file_path, content in skeleton_files.items():
                    self.project_context.update_file(file_path, content)
                
                self.console.print(f"[green]✓[/green] 已生成 {len(skeleton_files)} 个骨架文件")
                for file_path in skeleton_files.keys():
                    self.console.print(f"  [dim]- {file_path}[/dim]")
                self.console.print()
            except Exception as e:
                self.console.print(f"[yellow]⚠[/yellow] 骨架生成失败: {str(e)}")
                self.console.print("[yellow]继续执行常规流程...[/yellow]\n")

        # 1. 创建任务规划
        self.console.print("[bold cyan]步骤 1: 创建任务规划[/bold cyan]")
        plan = self.architect_agent.create_plan()
        self.console.print(f"[green]✓[/green] 已生成 {len(plan.tasks)} 个任务")
        self.console.print(f"计划ID: {plan.plan_id}")
        self.console.print(f"计划摘要: {plan.summary}\n")

        # 2. 按依赖关系排序任务
        sorted_tasks = self._topological_sort(plan.tasks)
        self.console.print(f"[green]✓[/green] 已按依赖关系排序 {len(sorted_tasks)} 个任务\n")

        # 3. 执行任务
        self.console.print("[bold cyan]步骤 2: 执行任务[/bold cyan]")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        ) as progress:
            for idx, task in enumerate(sorted_tasks, 1):
                task_progress = progress.add_task(
                    f"[{idx}/{len(sorted_tasks)}] {task.file_path}...", total=None
                )

                try:
                    # 生成代码
                    patch = self.codegen_agent.generate_code(task)

                    # 应用补丁
                    result = self.integration_agent.apply_patch(patch)

                    # 记录结果
                    if result.success:
                        results["success"].append(result)
                        
                        # ✅ 将生成的文件内容更新到 ProjectContext
                        self._update_context_for_task(task, patch)
                        
                        progress.update(
                            task_progress,
                            description=f"[green]✓[/green] [{idx}/{len(sorted_tasks)}] {task.file_path}",
                        )
                    else:
                        results["failed"].append(result)
                        progress.update(
                            task_progress,
                            description=f"[red]✗[/red] [{idx}/{len(sorted_tasks)}] {task.file_path}",
                        )

                        # 显示错误信息
                        for error in result.errors:
                            self.console.print(f"  [red]错误:[/red] {error}")

                except Exception as e:
                    # 创建失败结果
                    failed_result = IntegrationResult(
                        task_id=task.task_id,
                        success=False,
                        updated_files=[],
                        errors=[f"执行失败: {str(e)}"],
                    )
                    results["failed"].append(failed_result)

                    progress.update(
                        task_progress,
                        description=f"[red]✗[/red] [{idx}/{len(sorted_tasks)}] {task.file_path}",
                    )
                    self.console.print(f"  [red]异常:[/red] {str(e)}")

                progress.remove_task(task_progress)

        # 4. 一致性检查
        self.console.print("\n[bold cyan]步骤 3: 一致性检查[/bold cyan]")
        consistency_agent = ConsistencyCheckAgent(
            self.project_context,
            self.context_agent.blueprint
        )
        issues = consistency_agent.check(self.context_agent.project_root)
        
        if issues:
            self.console.print(f"[yellow]⚠[/yellow] 发现 {len(issues)} 个一致性问题")
            self.console.print("[dim]提示: 详细问题已在上方显示[/dim]")
        
        # 5. 生成项目文档和依赖文件
        if results["success"] and self.llm_client:
            self.console.print("\n[bold cyan]步骤 4: 生成项目文档[/bold cyan]")
            try:
                # 收集所有成功生成的文件
                all_generated_files = []
                for result in results["success"]:
                    all_generated_files.extend(result.updated_files)
                
                readme_generator = ReadmeGenerator(self.llm_client)
                
                # 生成 README
                readme_content = readme_generator.generate(
                    self.context_agent.blueprint,
                    self.context_agent.project_root,
                    all_generated_files,
                )
                
                # 保存 README
                readme_path = readme_generator.save_readme(
                    readme_content, self.context_agent.project_root
                )
                self.console.print(f"[green]✓[/green] 已生成项目文档: {readme_path.name}")
                
                # 生成并保存依赖文件
                requirements_content = readme_generator.generate_requirements(
                    self.context_agent.blueprint
                )
                
                if requirements_content:
                    req_path = readme_generator.save_requirements(
                        requirements_content,
                        self.context_agent.project_root,
                        self.context_agent.blueprint,
                    )
                    if req_path:
                        self.console.print(f"[green]✓[/green] 已生成依赖文件: {req_path.name}")
                
            except Exception as e:
                self.console.print(f"[yellow]⚠[/yellow] 生成文档失败: {str(e)}")

        # 6. 显示摘要
        self._print_summary(results)
        
        # 7. 显示 ProjectContext 统计信息
        self._print_context_statistics()

        return results

    def _topological_sort(self, tasks: List[Task]) -> List[Task]:
        """按依赖关系对任务进行拓扑排序

        Args:
            tasks: 任务列表

        Returns:
            排序后的任务列表
        """
        # 构建依赖图
        task_map = {task.file_path: task for task in tasks}
        in_degree = {task.file_path: 0 for task in tasks}
        adj_list: Dict[str, List[str]] = {task.file_path: [] for task in tasks}

        # 计算入度和邻接表
        for task in tasks:
            for dep in task.dependencies:
                if dep in task_map:
                    adj_list[dep].append(task.file_path)
                    in_degree[task.file_path] += 1

        # 拓扑排序（Kahn 算法）
        queue = [path for path, degree in in_degree.items() if degree == 0]
        sorted_paths = []

        while queue:
            current = queue.pop(0)
            sorted_paths.append(current)

            for neighbor in adj_list[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        # 检查是否有循环依赖
        if len(sorted_paths) != len(tasks):
            self.console.print("[yellow]警告: 检测到循环依赖，使用原始顺序[/yellow]")
            return tasks

        # 返回排序后的任务列表
        return [task_map[path] for path in sorted_paths]

    def _print_summary(self, results: Dict[str, List[IntegrationResult]]) -> None:
        """打印执行摘要

        Args:
            results: 执行结果字典
        """
        self.console.print("\n[bold cyan]执行摘要[/bold cyan]")
        self.console.print(f"[green]成功:[/green] {len(results['success'])} 个任务")
        self.console.print(f"[red]失败:[/red] {len(results['failed'])} 个任务")

        if results["success"]:
            self.console.print("\n[green]成功的文件:[/green]")
            for result in results["success"]:
                for file in result.updated_files:
                    self.console.print(f"  ✓ {file}")

        if results["failed"]:
            self.console.print("\n[red]失败的任务:[/red]")
            for result in results["failed"]:
                self.console.print(f"  ✗ 任务 {result.task_id}")
                for error in result.errors:
                    self.console.print(f"    - {error}")

    def _update_context_for_task(self, task: Task, patch: any) -> None:
        """
        将任务生成的文件内容更新到 ProjectContext
        
        Args:
            task: 当前任务
            patch: 生成的补丁（包含文件内容）
        """
        try:
            # 读取生成的文件内容
            file_path = self.context_agent.project_root / task.file_path
            if file_path.exists():
                content = file_path.read_text(encoding="utf-8")
                # 更新到 ProjectContext
                self.project_context.update_file(task.file_path, content)
        except Exception as e:
            self.console.print(f"[yellow]⚠[/yellow] 更新上下文失败 ({task.file_path}): {str(e)}")

    def _print_context_statistics(self) -> None:
        """打印 ProjectContext 统计信息"""
        stats = self.project_context.get_statistics()
        self.console.print("\n[bold cyan]上下文统计[/bold cyan]")
        self.console.print(f"已索引文件数: {stats['total_files']}")
        self.console.print(f"总代码行数: {stats['total_lines']}")
        self.console.print(f"总符号数: {stats['total_symbols']}")

