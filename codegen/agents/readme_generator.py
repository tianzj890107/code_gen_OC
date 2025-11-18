"""README Generator - 生成项目说明文档"""

from pathlib import Path
from typing import Dict, List, Optional

from codegen.models.blueprint import Blueprint
from codegen.utils.code_analyzer import CodeAnalyzer
from codegen.utils.llm_client import LLMClient


class ReadmeGenerator:
    """README 生成器 - 为生成的项目创建说明文档"""

    def __init__(self, llm_client: LLMClient):
        """初始化 README 生成器

        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client

    def generate(
        self, blueprint: Blueprint, project_root: Path, generated_files: List[str]
    ) -> str:
        """生成 README 文档

        Args:
            blueprint: Blueprint 对象
            project_root: 项目根目录
            generated_files: 生成的文件列表

        Returns:
            README 内容
        """
        # 分析项目结构
        project_structure = self._analyze_project_structure(project_root, generated_files)

        # 构建上下文
        context = self._build_context(blueprint, project_structure, generated_files)

        # 使用 LLM 生成 README
        readme_content = self._generate_with_llm(context)

        return readme_content

    def _analyze_project_structure(
        self, project_root: Path, generated_files: List[str]
    ) -> Dict[str, any]:
        """分析项目结构

        Args:
            project_root: 项目根目录
            generated_files: 生成的文件列表

        Returns:
            项目结构信息
        """
        structure = {
            "total_files": len(generated_files),
            "directories": set(),
            "file_types": {},
            "has_requirements": False,
            "has_tests": False,
            "entry_point": None,
        }

        for file_path in generated_files:
            # 记录目录
            parts = Path(file_path).parts
            if len(parts) > 1:
                structure["directories"].add(parts[0])

            # 记录文件类型
            ext = Path(file_path).suffix
            structure["file_types"][ext] = structure["file_types"].get(ext, 0) + 1

            # 检查特殊文件
            file_name = Path(file_path).name
            if file_name in ["requirements.txt", "package.json", "pom.xml"]:
                structure["has_requirements"] = True
            elif "test" in file_path.lower():
                structure["has_tests"] = True
            elif file_name in ["main.py", "app.py", "server.py", "index.js", "main.js"]:
                structure["entry_point"] = file_path

        structure["directories"] = list(structure["directories"])
        return structure

    def _build_context(
        self,
        blueprint: Blueprint,
        project_structure: Dict[str, any],
        generated_files: List[str],
    ) -> str:
        """构建生成上下文

        Args:
            blueprint: Blueprint 对象
            project_structure: 项目结构信息
            generated_files: 生成的文件列表

        Returns:
            上下文字符串
        """
        context_parts = []

        # 项目基本信息
        context_parts.append("# 项目信息")
        context_parts.append(f"项目名称: {blueprint.project.display_name}")
        context_parts.append(f"编程语言: {blueprint.project.language}")
        context_parts.append(f"使用框架: {blueprint.project.framework}")
        if blueprint.project.description:
            context_parts.append(f"项目描述: {blueprint.project.description}")
        context_parts.append("")

        # 模块信息
        context_parts.append("# 模块列表")
        for module in blueprint.modules:
            context_parts.append(f"- {module.name}: {module.description}")
        context_parts.append("")

        # API 信息
        context_parts.append("# API 列表")
        for api in blueprint.apis:
            context_parts.append(f"- {api.method} {api.path}: {api.description}")
        context_parts.append("")

        # 数据实体
        context_parts.append("# 数据实体")
        for entity in blueprint.entities:
            context_parts.append(f"- {entity.name}: {len(entity.fields)} 个字段")
        context_parts.append("")

        # 项目结构
        context_parts.append("# 生成的项目结构")
        context_parts.append(f"总文件数: {project_structure['total_files']}")
        context_parts.append(f"主要目录: {', '.join(project_structure['directories'])}")
        if project_structure["entry_point"]:
            context_parts.append(f"入口文件: {project_structure['entry_point']}")
        context_parts.append("")

        # 生成的文件列表
        context_parts.append("# 生成的文件")
        for file in sorted(generated_files)[:20]:  # 最多显示 20 个
            context_parts.append(f"- {file}")
        if len(generated_files) > 20:
            context_parts.append(f"... 以及其他 {len(generated_files) - 20} 个文件")
        context_parts.append("")

        # 技术规范
        context_parts.append("# 技术规范")
        context_parts.append(f"API 风格: {blueprint.conventions.api_style}")
        context_parts.append(f"错误处理: {blueprint.conventions.error_wrapper}")
        context_parts.append(f"日志格式: {blueprint.conventions.logging}")
        context_parts.append(f"测试框架: {blueprint.conventions.test_framework}")

        return "\n".join(context_parts)

    def _generate_with_llm(self, context: str) -> str:
        """使用 LLM 生成 README

        Args:
            context: 项目上下文

        Returns:
            README 内容
        """
        system_prompt = """你是一个技术文档编写专家。你的任务是根据项目信息生成一个专业的 README.md 文档。

README 必须包含以下部分：

1. **项目标题和简介**
   - 项目名称
   - 简短描述（1-2 句话）
   - 项目特性（列表形式）

2. **技术栈**
   - 编程语言
   - 使用的框架和库
   - 数据库等

3. **项目结构**
   - 目录结构说明
   - 主要模块介绍

4. **快速开始**
   - 环境要求
   - 安装步骤（详细的命令）
   - 运行步骤（详细的命令）
   - 如何访问应用

5. **API 文档**
   - 列出主要的 API 端点
   - 简要说明每个端点的功能

6. **开发指南**
   - 项目结构说明
   - 如何添加新功能
   - 代码规范

7. **测试**
   - 如何运行测试
   - 测试覆盖率

8. **部署**
   - 生产环境部署建议
   - 环境变量配置

要求：
1. 使用 Markdown 格式
2. 语言清晰、专业
3. 命令要具体、可执行
4. 适当使用 emoji 增加可读性
5. 根据具体的语言和框架给出准确的命令
6. 如果是 Python + FastAPI，要包含 uvicorn 启动命令
7. 如果有数据库，要说明如何初始化
8. 安装步骤要详细，包括虚拟环境创建

只返回 README 内容，不要包含其他解释。"""

        user_message = f"""请根据以下项目信息生成一个完整的 README.md 文档：

{context}

请生成一个详细、专业、易于理解的 README.md 文档。确保：
1. 所有命令都是可执行的
2. 安装和运行步骤清晰明确
3. 根据项目的实际语言和框架给出准确的指令
4. 包含必要的环境变量配置说明
5. 如果是 API 项目，要说明如何测试 API
"""

        try:
            readme_content = self.llm_client.chat(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.5,
                max_tokens=4000,
            )
            
            # 检查返回内容是否为空
            if not readme_content or not readme_content.strip():
                print("⚠ LLM 返回空内容，使用基本模板")
                return self._generate_basic_readme(context)
            
            return readme_content
        except Exception as e:
            # 如果 LLM 失败，返回基本的 README
            print(f"⚠ LLM 调用失败: {e}，使用基本模板")
            return self._generate_basic_readme(context)

    def _generate_basic_readme(self, context: str) -> str:
        """生成基本的 README（后备方案）

        Args:
            context: 项目上下文

        Returns:
            基本的 README 内容
        """
        # 从 context 中提取信息（简单解析）
        lines = context.split("\n")
        project_name = "Generated Project"
        language = "Unknown"
        framework = "Unknown"

        for line in lines:
            if "项目名称:" in line:
                project_name = line.split(":", 1)[1].strip()
            elif "编程语言:" in line:
                language = line.split(":", 1)[1].strip()
            elif "使用框架:" in line:
                framework = line.split(":", 1)[1].strip()

        return f"""# {project_name}

本项目由 Multi-Agent 代码生成系统自动生成。

## 技术栈

- **语言**: {language}
- **框架**: {framework}

## 项目结构

```
.
├── app/          # 应用主目录
├── models/       # 数据模型
├── services/     # 业务逻辑
└── api/          # API 路由
```

## 快速开始

### 环境要求

- Python 3.9+（如果是 Python 项目）
- 相关依赖包

### 安装

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\\Scripts\\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 运行

**重要**：请在项目根目录下运行以下命令：

```bash
# 如果是 FastAPI 项目（推荐方式）
uvicorn app.main:app --reload

# 或指定 host 和 port
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**注意**：
- 必须在项目根目录（包含 `app/` 文件夹的目录）下运行
- 不要在 `app/` 子目录下运行，否则会导致模块导入错误

### 访问应用

打开浏览器访问：http://localhost:8000

API 文档：http://localhost:8000/docs

## 开发

查看代码了解更多细节。

## 注意事项

本项目为自动生成的代码，可能需要根据实际需求进行调整和完善。

---

Generated by Multi-Agent Code Generation System
"""

    def generate_requirements(self, blueprint: Blueprint) -> str:
        """生成依赖文件内容

        Args:
            blueprint: Blueprint 对象

        Returns:
            依赖文件内容
        """
        language = blueprint.project.language.lower()
        framework = blueprint.project.framework.lower()

        # Python 项目
        if language == "python":
            return self._generate_python_requirements(framework)
        # Node.js 项目
        elif language in ["javascript", "typescript"]:
            return self._generate_nodejs_requirements(framework)
        # Java 项目
        elif language == "java":
            return self._generate_java_requirements(framework)
        else:
            return ""

    def _generate_python_requirements(self, framework: str) -> str:
        """生成 Python requirements.txt

        Args:
            framework: 框架名称

        Returns:
            requirements.txt 内容
        """
        requirements = []

        # FastAPI 项目
        if "fastapi" in framework:
            requirements.extend([
                "# FastAPI 核心依赖",
                "fastapi>=0.104.0",
                "uvicorn[standard]>=0.24.0",
                "pydantic>=2.0.0",
                "python-multipart>=0.0.6",
                "",
                "# 数据库相关",
                "sqlalchemy>=2.0.0",
                "psycopg2-binary>=2.9.0  # PostgreSQL",
                "alembic>=1.12.0  # 数据库迁移",
                "",
                "# 工具库",
                "python-dotenv>=1.0.0",
                "python-jose[cryptography]>=3.3.0  # JWT",
                "passlib[bcrypt]>=1.7.4  # 密码加密",
                "",
                "# 日志和监控",
                "python-json-logger>=2.0.7",
                "",
                "# 开发工具",
                "pytest>=7.4.0",
                "pytest-asyncio>=0.21.0",
                "httpx>=0.25.0  # 测试客户端",
                "black>=23.0.0",
                "isort>=5.12.0",
                "mypy>=1.5.0",
            ])

        # Django 项目
        elif "django" in framework:
            requirements.extend([
                "# Django 核心依赖",
                "django>=4.2.0",
                "djangorestframework>=3.14.0",
                "psycopg2-binary>=2.9.0",
                "",
                "# 工具库",
                "python-dotenv>=1.0.0",
                "django-cors-headers>=4.2.0",
                "",
                "# 开发工具",
                "pytest>=7.4.0",
                "pytest-django>=4.5.0",
            ])

        # Flask 项目
        elif "flask" in framework:
            requirements.extend([
                "# Flask 核心依赖",
                "flask>=3.0.0",
                "flask-restful>=0.3.10",
                "flask-sqlalchemy>=3.1.0",
                "psycopg2-binary>=2.9.0",
                "",
                "# 工具库",
                "python-dotenv>=1.0.0",
                "flask-cors>=4.0.0",
                "",
                "# 开发工具",
                "pytest>=7.4.0",
                "pytest-flask>=1.2.0",
            ])

        # 通用 Python 项目
        else:
            requirements.extend([
                "# 基础依赖",
                "pydantic>=2.0.0",
                "python-dotenv>=1.0.0",
                "",
                "# 开发工具",
                "pytest>=7.4.0",
                "black>=23.0.0",
                "mypy>=1.5.0",
            ])

        return "\n".join(requirements) + "\n"

    def _generate_nodejs_requirements(self, framework: str) -> str:
        """生成 Node.js package.json 基础内容

        Args:
            framework: 框架名称

        Returns:
            package.json 提示信息
        """
        # 返回提示，因为 package.json 需要更复杂的结构
        return """# Node.js 项目
# 请使用 npm 或 yarn 初始化项目：
# npm init -y
# 然后安装依赖

# Express 项目示例：
# npm install express cors dotenv
# npm install --save-dev nodemon typescript @types/node @types/express
"""

    def _generate_java_requirements(self, framework: str) -> str:
        """生成 Java 依赖提示

        Args:
            framework: 框架名称

        Returns:
            依赖提示信息
        """
        return """# Java 项目
# Maven 项目请编辑 pom.xml
# Gradle 项目请编辑 build.gradle
"""

    def save_readme(self, readme_content: str, project_root: Path) -> Path:
        """保存 README 文件

        Args:
            readme_content: README 内容
            project_root: 项目根目录

        Returns:
            README 文件路径
        """
        readme_path = project_root / "README.md"

        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme_content)

        return readme_path

    def save_requirements(
        self, requirements_content: str, project_root: Path, blueprint: Blueprint
    ) -> Optional[Path]:
        """保存依赖文件

        Args:
            requirements_content: 依赖文件内容
            project_root: 项目根目录
            blueprint: Blueprint 对象

        Returns:
            依赖文件路径，如果未生成则返回 None
        """
        if not requirements_content:
            return None

        language = blueprint.project.language.lower()

        # Python 项目
        if language == "python":
            req_path = project_root / "requirements.txt"
        # Node.js 项目（提示信息）
        elif language in ["javascript", "typescript"]:
            req_path = project_root / "DEPENDENCIES.md"
        # Java 项目（提示信息）
        elif language == "java":
            req_path = project_root / "DEPENDENCIES.md"
        else:
            return None

        with open(req_path, "w", encoding="utf-8") as f:
            f.write(requirements_content)

        return req_path

