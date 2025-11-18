"""
项目上下文中心 - 管理代码生成过程中的文件内容
"""
import ast
from pathlib import Path
from typing import Dict, List, Optional, Set

from rich.console import Console


class ProjectContext:
    """
    项目级上下文中心，负责：
    1. 存储已生成文件的内容
    2. 提供依赖文件查询
    3. 提取文件中的类、函数定义
    """

    def __init__(self):
        self.files: Dict[str, str] = {}  # path -> content
        self.file_symbols: Dict[str, Set[str]] = {}  # path -> {class_names, func_names}
        self.console = Console()

    def update_file(self, path: str, content: str) -> None:
        """
        更新文件内容到上下文中
        
        Args:
            path: 文件路径（相对于项目根目录）
            content: 文件内容
        """
        self.files[path] = content
        self._extract_symbols(path, content)
        self.console.print(f"[dim]  → ProjectContext 已更新: {path}[/dim]")

    def get_file(self, path: str) -> Optional[str]:
        """
        获取单个文件内容
        
        Args:
            path: 文件路径
            
        Returns:
            文件内容，如果不存在返回 None
        """
        return self.files.get(path)

    def get_files(self, paths: List[str]) -> Dict[str, str]:
        """
        批量获取文件内容
        
        Args:
            paths: 文件路径列表
            
        Returns:
            {path: content} 字典
        """
        return {p: self.files[p] for p in paths if p in self.files}

    def has_file(self, path: str) -> bool:
        """检查文件是否已存在于上下文中"""
        return path in self.files

    def get_file_symbols(self, path: str) -> Set[str]:
        """
        获取文件中定义的符号（类名、函数名）
        
        Args:
            path: 文件路径
            
        Returns:
            符号名称集合
        """
        return self.file_symbols.get(path, set())

    def _extract_symbols(self, path: str, content: str) -> None:
        """
        从文件内容中提取符号定义
        
        Args:
            path: 文件路径
            content: 文件内容
        """
        if not path.endswith('.py'):
            return

        try:
            tree = ast.parse(content)
            symbols = set()

            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    symbols.add(node.name)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    # 只记录顶层函数，不记录类方法
                    if isinstance(getattr(node, 'parent', None), ast.Module):
                        symbols.add(node.name)

            self.file_symbols[path] = symbols
        except SyntaxError:
            # 如果解析失败，跳过符号提取
            self.file_symbols[path] = set()

    def build_dependency_context(
        self, 
        dependencies: List[str], 
        max_lines_per_file: int = 200
    ) -> str:
        """
        构建依赖文件的上下文字符串，用于注入到 LLM prompt
        
        Args:
            dependencies: 依赖文件路径列表
            max_lines_per_file: 每个文件最多显示的行数
            
        Returns:
            格式化的依赖文件内容字符串
        """
        if not dependencies:
            return ""

        context_parts = []
        context_parts.append("## 依赖文件内容（必须严格遵循这些定义）：\n")

        for dep_path in dependencies:
            content = self.get_file(dep_path)
            
            if content:
                # 截断过长的内容
                lines = content.split('\n')
                if len(lines) > max_lines_per_file:
                    truncated_content = '\n'.join(lines[:max_lines_per_file])
                    truncated_content += f"\n\n... (文件过长，已截断，共 {len(lines)} 行)"
                else:
                    truncated_content = content

                symbols = self.get_file_symbols(dep_path)
                symbol_info = f" (定义的类/函数: {', '.join(sorted(symbols))})" if symbols else ""

                context_parts.append(f"### 文件: {dep_path}{symbol_info}\n")
                context_parts.append(f"```python\n{truncated_content}\n```\n")
            else:
                context_parts.append(f"### 文件: {dep_path}\n")
                context_parts.append("⚠️ 该文件尚未生成或内容为空\n")

        context_parts.append("\n**重要提示**：")
        context_parts.append("- 必须使用上述文件中已定义的类名和函数名")
        context_parts.append("- 不要自行编造或修改类名")
        context_parts.append("- 如果发现命名不合理，请在注释中说明，但不要改动实际类名\n")

        return "\n".join(context_parts)

    def get_all_files(self) -> Dict[str, str]:
        """获取所有已生成的文件"""
        return self.files.copy()

    def get_statistics(self) -> Dict[str, int]:
        """获取上下文统计信息"""
        total_files = len(self.files)
        total_lines = sum(content.count('\n') for content in self.files.values())
        total_symbols = sum(len(symbols) for symbols in self.file_symbols.values())

        return {
            "total_files": total_files,
            "total_lines": total_lines,
            "total_symbols": total_symbols,
        }

    def clear(self) -> None:
        """清空上下文"""
        self.files.clear()
        self.file_symbols.clear()

