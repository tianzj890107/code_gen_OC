"""Context Agent - 上下文和索引管理"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from codegen.models.blueprint import Blueprint, BlueprintRefs
from codegen.utils.code_analyzer import CodeAnalyzer, CodeSymbol


class ContextAgent:
    """Context Agent - 管理 Blueprint 和项目索引，提供统一的上下文访问"""

    def __init__(self, blueprint: Blueprint, project_root: Path):
        """初始化 Context Agent

        Args:
            blueprint: Blueprint 对象
            project_root: 项目根目录
        """
        self.blueprint = blueprint
        self.project_root = project_root
        self.code_analyzer = CodeAnalyzer(project_root)

        # 初始化时分析项目
        self._initialize_index()

    def _initialize_index(self) -> None:
        """初始化项目索引"""
        if self.project_root.exists():
            self.code_analyzer.analyze_project()

    def get_blueprint_slice(self, blueprint_refs: BlueprintRefs) -> Dict[str, Any]:
        """获取 Blueprint 的特定片段

        Args:
            blueprint_refs: Blueprint 引用

        Returns:
            包含引用数据的字典
        """
        slice_data: Dict[str, Any] = {
            "apis": [],
            "entities": [],
            "modules": [],
            "conventions": self.blueprint.conventions.model_dump(),
        }

        # 获取 API 定义
        for api_name in blueprint_refs.apis:
            api = self.blueprint.get_api_by_name(api_name)
            if api:
                slice_data["apis"].append(api.model_dump())

        # 获取实体定义
        for entity_name in blueprint_refs.entities:
            entity = self.blueprint.get_entity_by_name(entity_name)
            if entity:
                slice_data["entities"].append(entity.model_dump())

        # 获取模块定义
        for module_name in blueprint_refs.modules:
            module = self.blueprint.get_module_by_name(module_name)
            if module:
                slice_data["modules"].append(module.model_dump())

        return slice_data

    def get_project_conventions(self) -> Dict[str, Any]:
        """获取项目技术规范

        Returns:
            规范字典
        """
        return self.blueprint.conventions.model_dump()

    def find_route_by_path(self, path: str) -> Optional[str]:
        """根据路由路径查找对应的文件

        Args:
            path: 路由路径

        Returns:
            文件路径，如果没找到则返回 None
        """
        # 这里简化实现，实际可以更复杂的匹配逻辑
        # 例如，FastAPI 的路由通常在 api/ 目录下
        for symbol in self.code_analyzer.symbols:
            if "route" in symbol.name.lower() or "api" in symbol.file_path.lower():
                # 需要更复杂的匹配逻辑
                pass

        return None

    def find_entity_definition(self, name: str) -> Optional[CodeSymbol]:
        """查找实体定义

        Args:
            name: 实体名称

        Returns:
            代码符号，如果没找到则返回 None
        """
        return self.code_analyzer.find_symbol(name)

    def list_files_by_module(self, module_name: str) -> List[str]:
        """列出模块相关的文件

        Args:
            module_name: 模块名称

        Returns:
            文件路径列表
        """
        files = []
        for file_path in self.code_analyzer.list_all_files():
            # 简单匹配：如果文件路径包含模块名
            if module_name in file_path:
                files.append(file_path)

        return files

    def get_file_summary(self, file_path: str) -> Dict[str, Any]:
        """获取文件摘要

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            文件摘要字典
        """
        return self.code_analyzer.get_file_summary(file_path)

    def get_dependency_snippets(self, dependencies: List[str]) -> Dict[str, str]:
        """获取依赖文件的代码摘要

        Args:
            dependencies: 依赖文件路径列表

        Returns:
            文件路径 -> 摘要内容的字典
        """
        snippets = {}

        for dep_path in dependencies:
            full_path = self.project_root / dep_path
            if full_path.exists():
                # 获取文件摘要
                summary = self.get_file_summary(dep_path)

                # 格式化摘要
                snippet_parts = [f"# File: {dep_path}\n"]

                if summary["classes"]:
                    snippet_parts.append("\n## Classes:")
                    for cls in summary["classes"]:
                        snippet_parts.append(
                            f"  - {cls['name']} (line {cls['line']}): {cls['docstring'] or 'No description'}"
                        )

                if summary["functions"]:
                    snippet_parts.append("\n## Functions:")
                    for func in summary["functions"]:
                        snippet_parts.append(
                            f"  - {func['name']} (line {func['line']}): {func['docstring'] or 'No description'}"
                        )

                snippets[dep_path] = "\n".join(snippet_parts)

        return snippets

    def get_project_structure(self) -> Dict[str, Any]:
        """获取项目结构摘要

        Returns:
            项目结构字典
        """
        return self.code_analyzer.get_project_structure()

    def refresh_index(self) -> None:
        """刷新项目索引"""
        self.code_analyzer.analyze_project()

    def file_exists(self, file_path: str) -> bool:
        """检查文件是否存在

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            文件是否存在
        """
        full_path = self.project_root / file_path
        return full_path.exists()

    def read_file_content(self, file_path: str) -> Optional[str]:
        """读取文件内容

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            文件内容，如果文件不存在则返回 None
        """
        full_path = self.project_root / file_path
        if not full_path.exists():
            return None

        try:
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"读取文件 {file_path} 失败: {e}")
            return None

