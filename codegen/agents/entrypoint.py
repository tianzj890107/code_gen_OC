"""EntryPoint Agent - 生成应用入口骨架"""

from pathlib import Path
from typing import Dict, List

from codegen.models.blueprint import Blueprint
from codegen.utils.llm_client import LLMClient


class EntryPointAgent:
    """EntryPoint Agent - 负责生成应用入口文件骨架
    
    确保所有项目都遵循统一的入口模式（工厂模式）
    """

    def __init__(self, llm_client: LLMClient):
        """初始化 EntryPoint Agent
        
        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client

    def generate_skeleton(
        self, blueprint: Blueprint, project_root: Path
    ) -> Dict[str, str]:
        """生成应用入口骨架文件
        
        Args:
            blueprint: Blueprint 定义
            project_root: 项目根目录
            
        Returns:
            生成的文件映射 {file_path: content}
        """
        generated_files = {}
        
        # 获取应用入口规范
        app_entry = blueprint.conventions.app_entry
        language = blueprint.project.language.lower()
        framework = blueprint.project.framework.lower()
        
        if language == "python":
            generated_files.update(
                self._generate_python_skeleton(blueprint, app_entry, framework)
            )
        # 可以扩展其他语言
        
        # 写入文件
        for file_path, content in generated_files.items():
            full_path = project_root / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
        
        return generated_files

    def _generate_python_skeleton(
        self, blueprint: Blueprint, app_entry, framework: str
    ) -> Dict[str, str]:
        """生成 Python 项目骨架
        
        Args:
            blueprint: Blueprint 定义
            app_entry: 应用入口规范
            framework: 框架名称
            
        Returns:
            文件映射
        """
        files = {}
        
        # 生成 app/__init__.py
        if app_entry.pattern == "factory":
            files["app/__init__.py"] = f'''"""应用包初始化"""

from .main import {app_entry.factory_name}

__all__ = ["{app_entry.factory_name}"]
'''
        else:
            files["app/__init__.py"] = f'''"""应用包初始化"""

from .main import {app_entry.app_variable}

__all__ = ["{app_entry.app_variable}"]
'''
        
        # 生成 app/main.py
        if "fastapi" in framework:
            files["app/main.py"] = self._generate_fastapi_skeleton(blueprint, app_entry)
        elif "django" in framework:
            files["app/main.py"] = self._generate_django_skeleton(blueprint, app_entry)
        elif "flask" in framework:
            files["app/main.py"] = self._generate_flask_skeleton(blueprint, app_entry)
        else:
            files["app/main.py"] = self._generate_generic_skeleton(blueprint, app_entry)
        
        return files

    def _generate_fastapi_skeleton(self, blueprint: Blueprint, app_entry) -> str:
        """生成 FastAPI 骨架"""
        project_name = blueprint.project.display_name
        project_desc = blueprint.project.description or project_name
        
        if app_entry.pattern == "factory":
            return f'''"""FastAPI 应用入口（工厂模式）

本文件由 EntryPointAgent 生成，定义应用的骨架结构。
后续 Agent 只应在标记的位置添加功能，不应修改整体结构。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def {app_entry.factory_name}() -> FastAPI:
    """创建并配置 FastAPI 应用实例
    
    Returns:
        配置好的 FastAPI 应用实例
    """
    {app_entry.app_variable} = FastAPI(
        title="{project_name}",
        description="{project_desc}",
        version="1.0.0",
    )
    
    # 配置 CORS
    {app_entry.app_variable}.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # TODO: 在此处注册路由
    # 示例：
    # from app.api.routes import router
    # {app_entry.app_variable}.include_router(router, prefix="/api")
    
    # TODO: 在此处添加健康检查
    @{app_entry.app_variable}.get("/health")
    async def health_check():
        return {{"status": "ok"}}
    
    return {app_entry.app_variable}


# 为 uvicorn 提供应用实例
{app_entry.app_variable} = {app_entry.factory_name}()
'''
        else:
            return f'''"""FastAPI 应用入口（实例模式）

本文件由 EntryPointAgent 生成，定义应用的骨架结构。
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

{app_entry.app_variable} = FastAPI(
    title="{project_name}",
    description="{project_desc}",
    version="1.0.0",
)

# 配置 CORS
{app_entry.app_variable}.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# TODO: 在此处注册路由

@{app_entry.app_variable}.get("/health")
async def health_check():
    return {{"status": "ok"}}
'''

    def _generate_flask_skeleton(self, blueprint: Blueprint, app_entry) -> str:
        """生成 Flask 骨架"""
        project_name = blueprint.project.display_name
        
        if app_entry.pattern == "factory":
            return f'''"""Flask 应用入口（工厂模式）"""

from flask import Flask
from flask_cors import CORS


def {app_entry.factory_name}() -> Flask:
    """创建并配置 Flask 应用实例
    
    Returns:
        配置好的 Flask 应用实例
    """
    {app_entry.app_variable} = Flask(__name__)
    CORS({app_entry.app_variable})
    
    # TODO: 在此处注册蓝图
    # from app.api import api_bp
    # {app_entry.app_variable}.register_blueprint(api_bp, url_prefix="/api")
    
    @{app_entry.app_variable}.route("/health")
    def health_check():
        return {{"status": "ok"}}
    
    return {app_entry.app_variable}


# 为开发服务器提供应用实例
{app_entry.app_variable} = {app_entry.factory_name}()
'''
        else:
            return f'''"""Flask 应用入口（实例模式）"""

from flask import Flask
from flask_cors import CORS

{app_entry.app_variable} = Flask(__name__)
CORS({app_entry.app_variable})

# TODO: 在此处注册蓝图

@{app_entry.app_variable}.route("/health")
def health_check():
    return {{"status": "ok"}}
'''

    def _generate_django_skeleton(self, blueprint: Blueprint, app_entry) -> str:
        """生成 Django 骨架（仅提示）"""
        return '''"""Django 应用入口

Django 项目使用标准的 settings.py 和 urls.py 结构。
请参考 Django 文档配置项目。
"""
'''

    def _generate_generic_skeleton(self, blueprint: Blueprint, app_entry) -> str:
        """生成通用骨架"""
        if app_entry.pattern == "factory":
            return f'''"""应用入口（工厂模式）"""


def {app_entry.factory_name}():
    """创建应用实例"""
    # TODO: 实现应用初始化逻辑
    pass
'''
        else:
            return '''"""应用入口"""

# TODO: 实现应用逻辑
'''

