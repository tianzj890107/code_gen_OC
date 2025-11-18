"""代码分析工具"""

import ast
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class CodeSymbol:
    """代码符号（类、函数等）"""

    def __init__(
        self, name: str, type: str, file_path: str, line_number: int, docstring: Optional[str] = None
    ):
        self.name = name
        self.type = type  # 'class', 'function', 'method'
        self.file_path = file_path
        self.line_number = line_number
        self.docstring = docstring

    def __repr__(self) -> str:
        return f"CodeSymbol(name='{self.name}', type='{self.type}', file='{self.file_path}')"


class CodeAnalyzer:
    """代码分析器，用于提取代码结构信息"""

    def __init__(self, project_root: Path):
        """初始化代码分析器

        Args:
            project_root: 项目根目录
        """
        self.project_root = project_root
        self.symbols: List[CodeSymbol] = []

    def analyze_project(self) -> None:
        """分析整个项目"""
        self.symbols = []

        # 遍历所有 Python 文件
        for py_file in self.project_root.rglob("*.py"):
            if self._should_skip_file(py_file):
                continue

            try:
                self.analyze_file(py_file)
            except Exception as e:
                print(f"分析文件 {py_file} 时出错: {e}")

    def analyze_file(self, file_path: Path) -> List[CodeSymbol]:
        """分析单个文件

        Args:
            file_path: 文件路径

        Returns:
            文件中的符号列表
        """
        file_symbols = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            tree = ast.parse(content)
            relative_path = str(file_path.relative_to(self.project_root))

            # 先找出所有类，记录它们的方法
            class_methods = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    # 记录类的符号
                    symbol = CodeSymbol(
                        name=node.name,
                        type="class",
                        file_path=relative_path,
                        line_number=node.lineno,
                        docstring=ast.get_docstring(node),
                    )
                    file_symbols.append(symbol)
                    self.symbols.append(symbol)
                    
                    # 记录类中的所有方法名
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            class_methods.add(id(item))
            
            # 再处理函数
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    # 判断是函数还是方法（通过检查是否在类方法集合中）
                    is_method = id(node) in class_methods
                    
                    symbol = CodeSymbol(
                        name=node.name,
                        type="method" if is_method else "function",
                        file_path=relative_path,
                        line_number=node.lineno,
                        docstring=ast.get_docstring(node),
                    )
                    file_symbols.append(symbol)
                    self.symbols.append(symbol)

        except Exception as e:
            print(f"解析文件 {file_path} 的 AST 时出错: {e}")

        return file_symbols

    def find_symbol(self, name: str) -> Optional[CodeSymbol]:
        """查找符号

        Args:
            name: 符号名称

        Returns:
            找到的符号，如果没找到则返回 None
        """
        for symbol in self.symbols:
            if symbol.name == name:
                return symbol
        return None

    def find_symbols_by_type(self, symbol_type: str) -> List[CodeSymbol]:
        """按类型查找符号

        Args:
            symbol_type: 符号类型 ('class', 'function', 'method')

        Returns:
            符号列表
        """
        return [symbol for symbol in self.symbols if symbol.type == symbol_type]

    def get_file_summary(self, file_path: str) -> Dict[str, Any]:
        """获取文件摘要

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            文件摘要字典
        """
        file_symbols = [symbol for symbol in self.symbols if symbol.file_path == file_path]

        classes = [s for s in file_symbols if s.type == "class"]
        functions = [s for s in file_symbols if s.type == "function"]
        methods = [s for s in file_symbols if s.type == "method"]

        return {
            "file_path": file_path,
            "classes": [{"name": c.name, "line": c.line_number, "docstring": c.docstring} for c in classes],
            "functions": [{"name": f.name, "line": f.line_number, "docstring": f.docstring} for f in functions],
            "methods": [{"name": m.name, "line": m.line_number, "docstring": m.docstring} for m in methods],
        }

    def list_all_files(self) -> List[str]:
        """列出所有 Python 文件

        Returns:
            文件路径列表（相对于项目根目录）
        """
        files = []
        for py_file in self.project_root.rglob("*.py"):
            if not self._should_skip_file(py_file):
                files.append(str(py_file.relative_to(self.project_root)))
        return files

    def _should_skip_file(self, file_path: Path) -> bool:
        """判断是否应该跳过文件

        Args:
            file_path: 文件路径

        Returns:
            是否跳过
        """
        skip_dirs = {"__pycache__", ".git", ".venv", "venv", "env", "node_modules"}

        # 检查文件路径中是否包含要跳过的目录
        for part in file_path.parts:
            if part in skip_dirs:
                return True

        return False

    def get_project_structure(self) -> Dict[str, Any]:
        """获取项目结构摘要

        Returns:
            项目结构字典
        """
        structure = {
            "total_files": len(self.list_all_files()),
            "total_classes": len(self.find_symbols_by_type("class")),
            "total_functions": len(self.find_symbols_by_type("function")),
            "total_methods": len(self.find_symbols_by_type("method")),
            "files": {},
        }

        # 按文件组织符号
        for symbol in self.symbols:
            if symbol.file_path not in structure["files"]:
                structure["files"][symbol.file_path] = {
                    "classes": [],
                    "functions": [],
                    "methods": [],
                }

            structure["files"][symbol.file_path][f"{symbol.type}s"].append(
                {"name": symbol.name, "line": symbol.line_number}
            )

        return structure

