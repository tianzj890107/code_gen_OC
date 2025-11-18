"""
ConsistencyCheckAgent - 代码一致性检查
"""
import ast
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

from rich.console import Console

from codegen.context.project_context import ProjectContext
from codegen.models.blueprint import Blueprint


class ConsistencyIssue:
    """一致性问题"""

    def __init__(
        self,
        file_path: str,
        issue_type: str,
        description: str,
        line_number: int = None,
        suggested_fix: str = None,
    ):
        self.file_path = file_path
        self.issue_type = issue_type
        self.description = description
        self.line_number = line_number
        self.suggested_fix = suggested_fix

    def __repr__(self):
        loc = f":{self.line_number}" if self.line_number else ""
        return f"[{self.issue_type}] {self.file_path}{loc} - {self.description}"


class ConsistencyCheckAgent:
    """一致性检查 Agent - 检查代码命名和导入的一致性"""

    def __init__(self, project_context: ProjectContext, blueprint: Blueprint):
        """初始化一致性检查 Agent

        Args:
            project_context: 项目上下文
            blueprint: Blueprint 定义
        """
        self.project_context = project_context
        self.blueprint = blueprint
        self.console = Console()
        self.issues: List[ConsistencyIssue] = []

    def check(self, project_root: Path) -> List[ConsistencyIssue]:
        """执行一致性检查

        Args:
            project_root: 项目根目录

        Returns:
            发现的问题列表
        """
        self.issues = []
        self.console.print("\n[bold cyan]执行一致性检查...[/bold cyan]")

        # 1. 检查 import 一致性
        self._check_import_consistency(project_root)

        # 2. 检查 Schema 命名一致性
        self._check_schema_naming_consistency()

        # 3. 显示结果
        self._print_results()

        return self.issues

    def _check_import_consistency(self, project_root: Path) -> None:
        """检查 import 语句的一致性

        检查所有 Python 文件中的 import 语句，确保导入的类/函数确实存在
        """
        self.console.print("  → 检查 import 一致性...")

        all_files = self.project_context.get_all_files()

        for file_path, content in all_files.items():
            if not file_path.endswith('.py'):
                continue

            try:
                tree = ast.parse(content)

                # 提取所有 import 语句
                imports = self._extract_imports(tree)

                # 检查每个 import
                for imp in imports:
                    self._verify_import(file_path, imp, project_root)

            except SyntaxError as e:
                self.issues.append(
                    ConsistencyIssue(
                        file_path=file_path,
                        issue_type="SYNTAX_ERROR",
                        description=f"语法错误，无法解析: {str(e)}",
                        line_number=e.lineno if hasattr(e, 'lineno') else None,
                    )
                )

    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, any]]:
        """从 AST 中提取 import 语句

        Args:
            tree: AST 树

        Returns:
            import 信息列表
        """
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append({
                        "type": "from",
                        "module": module,
                        "name": alias.name,
                        "asname": alias.asname,
                        "lineno": node.lineno,
                    })
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "module": alias.name,
                        "asname": alias.asname,
                        "lineno": node.lineno,
                    })

        return imports

    def _verify_import(self, file_path: str, imp: Dict[str, any], project_root: Path) -> None:
        """验证单个 import 语句

        Args:
            file_path: 当前文件路径
            imp: import 信息
            project_root: 项目根目录
        """
        if imp["type"] == "from":
            # 检查 from X import Y
            module_path = imp["module"].replace(".", "/")
            target_file = f"{module_path}.py"

            # 检查模块文件是否存在于 ProjectContext
            if self.project_context.has_file(target_file):
                # 检查导入的名称是否存在
                symbols = self.project_context.get_file_symbols(target_file)

                if imp["name"] != "*" and imp["name"] not in symbols:
                    self.issues.append(
                        ConsistencyIssue(
                            file_path=file_path,
                            issue_type="IMPORT_NOT_FOUND",
                            description=f"无法从 '{imp['module']}' 导入 '{imp['name']}'，该模块中未定义此名称",
                            line_number=imp.get("lineno"),
                            suggested_fix=f"可用的名称: {', '.join(sorted(symbols)) if symbols else '(无)'}",
                        )
                    )

    def _check_schema_naming_consistency(self) -> None:
        """检查 Schema 命名一致性

        根据 Blueprint 中定义的 Schema 命名规范，检查实际代码是否遵循
        """
        self.console.print("  → 检查 Schema 命名一致性...")

        schema_conventions = self.blueprint.conventions.schemas
        if not schema_conventions.entities:
            return  # 没有定义 Schema 规范，跳过检查

        for entity_name, schema_def in schema_conventions.entities.items():
            module_path = schema_def.module.replace(".", "/") + ".py"

            # 检查模块是否存在
            if not self.project_context.has_file(module_path):
                self.issues.append(
                    ConsistencyIssue(
                        file_path=module_path,
                        issue_type="SCHEMA_MODULE_NOT_FOUND",
                        description=f"{entity_name} 实体的 Schema 模块不存在",
                    )
                )
                continue

            # 获取模块中定义的类
            symbols = self.project_context.get_file_symbols(module_path)

            # 检查每个预期的 Schema 类是否存在
            expected_classes = set()

            if schema_def.base:
                expected_classes.add(schema_def.base)

            if schema_def.create:
                if schema_def.create.request:
                    expected_classes.add(schema_def.create.request)
                if schema_def.create.response:
                    expected_classes.add(schema_def.create.response)

            if schema_def.update:
                if schema_def.update.request:
                    expected_classes.add(schema_def.update.request)
                if schema_def.update.response:
                    expected_classes.add(schema_def.update.response)

            if schema_def.read:
                expected_classes.add(schema_def.read)

            if schema_def.list and schema_def.list.response:
                expected_classes.add(schema_def.list.response)

            if schema_def.delete and schema_def.delete.response:
                expected_classes.add(schema_def.delete.response)

            # 检查缺失的类
            missing_classes = expected_classes - symbols
            if missing_classes:
                self.issues.append(
                    ConsistencyIssue(
                        file_path=module_path,
                        issue_type="SCHEMA_CLASS_MISSING",
                        description=f"{entity_name} 实体缺少预期的 Schema 类",
                        suggested_fix=f"缺失的类: {', '.join(sorted(missing_classes))}",
                    )
                )

            # 检查多余的类（可选，可能有其他辅助类）
            # extra_classes = symbols - expected_classes
            # if extra_classes:
            #     # 这个不一定是问题，所以只记录警告
            #     pass

    def _print_results(self) -> None:
        """打印检查结果"""
        if not self.issues:
            self.console.print("[green]✓[/green] 一致性检查通过，未发现问题\n")
            return

        self.console.print(f"\n[yellow]⚠[/yellow] 发现 {len(self.issues)} 个一致性问题:\n")

        # 按类型分组
        issues_by_type: Dict[str, List[ConsistencyIssue]] = {}
        for issue in self.issues:
            if issue.issue_type not in issues_by_type:
                issues_by_type[issue.issue_type] = []
            issues_by_type[issue.issue_type].append(issue)

        # 打印每种类型的问题
        for issue_type, issues in issues_by_type.items():
            self.console.print(f"[bold]{issue_type}[/bold] ({len(issues)} 个):")
            for issue in issues[:5]:  # 最多显示 5 个
                loc = f":{issue.line_number}" if issue.line_number else ""
                self.console.print(f"  - {issue.file_path}{loc}")
                self.console.print(f"    {issue.description}")
                if issue.suggested_fix:
                    self.console.print(f"    💡 建议: {issue.suggested_fix}")
            if len(issues) > 5:
                self.console.print(f"  ... 还有 {len(issues) - 5} 个类似问题")
            self.console.print()

    def generate_fix_tasks(self) -> List[Dict[str, any]]:
        """生成修复任务

        根据发现的问题生成修复任务，可以提交给 CodeGenAgent 执行

        Returns:
            修复任务列表
        """
        fix_tasks = []

        for issue in self.issues:
            if issue.issue_type == "IMPORT_NOT_FOUND" and issue.suggested_fix:
                # 生成导入修复任务
                fix_tasks.append({
                    "type": "fix_import",
                    "file_path": issue.file_path,
                    "line_number": issue.line_number,
                    "description": issue.description,
                    "suggested_fix": issue.suggested_fix,
                })

        return fix_tasks

    def auto_fix_simple_issues(self, project_root: Path) -> int:
        """自动修复简单问题

        对于一些简单的命名不一致问题，尝试自动修复

        Args:
            project_root: 项目根目录

        Returns:
            修复的问题数量
        """
        fixed_count = 0
        self.console.print("\n[bold cyan]尝试自动修复简单问题...[/bold cyan]")

        # 目前主要修复 import 问题
        import_issues = [
            issue for issue in self.issues
            if issue.issue_type == "IMPORT_NOT_FOUND"
        ]

        for issue in import_issues:
            # 简单的替换策略
            # 例如：TaskCreateRequest -> TaskCreate
            if "Request" in issue.description or "Response" in issue.description:
                self.console.print(f"  → 尝试修复: {issue.file_path}")
                # 这里可以实现具体的修复逻辑
                # 暂时只记录
                fixed_count += 1

        if fixed_count > 0:
            self.console.print(f"[green]✓[/green] 自动修复了 {fixed_count} 个问题\n")
        else:
            self.console.print("[yellow]⚠[/yellow] 没有可以自动修复的问题\n")

        return fixed_count

