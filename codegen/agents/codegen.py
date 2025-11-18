"""CodeGen Agent - 单文件代码生成和修改"""

from typing import Any, Dict, Optional

from codegen.models.blueprint import CodePatch, Task
from codegen.utils.llm_client import LLMClient
from codegen.agents.context import ContextAgent
from codegen.context.project_context import ProjectContext


class CodeGenAgent:
    """CodeGen Agent - 负责生成或修改单个文件的代码"""

    def __init__(self, llm_client: LLMClient, context_agent: ContextAgent):
        """初始化 CodeGen Agent

        Args:
            llm_client: LLM 客户端
            context_agent: 上下文管理 Agent
        """
        self.llm_client = llm_client
        self.context_agent = context_agent
        self.project_context: Optional[ProjectContext] = None

    def set_project_context(self, project_context: ProjectContext) -> None:
        """设置项目上下文

        Args:
            project_context: 项目级上下文对象
        """
        self.project_context = project_context

    def generate_code(self, task: Task) -> CodePatch:
        """生成代码

        Args:
            task: 任务定义

        Returns:
            代码补丁对象
        """
        # 构建上下文
        context = self._build_task_context(task)

        # 检查文件是否存在
        file_exists = self.context_agent.file_exists(task.file_path)

        if file_exists:
            # 修改现有文件
            return self._update_file(task, context)
        else:
            # 创建新文件
            return self._create_file(task, context)

    def _build_task_context(self, task: Task) -> Dict[str, Any]:
        """构建任务上下文

        Args:
            task: 任务定义

        Returns:
            上下文字典
        """
        context: Dict[str, Any] = {
            "file_path": task.file_path,
            "purpose": task.purpose,
            "file_content": None,
            "blueprint_slice": {},
            "dependencies": {},
            "dependency_context": "",  # 来自 ProjectContext 的依赖文件完整内容
            "conventions": {},
            "context_summary": "",  # ✅ 新增：上下文需求的说明
        }

        # 获取当前文件内容（如果存在）
        context["file_content"] = self.context_agent.read_file_content(task.file_path)

        # ✅ 使用任务的 context_requirements 构建精确的上下文
        if task.context_requirements:
            context["context_summary"] = task.context_requirements.context_summary
            
            # 根据 context_requirements 获取依赖文件
            dependency_files = task.context_requirements.dependency_files
            if self.project_context and dependency_files:
                context["dependency_context"] = self.project_context.build_dependency_context(
                    dependency_files,
                    max_lines_per_file=200
                )
            
            # 根据 related_apis/entities 获取 Blueprint 片段
            from codegen.models.blueprint import BlueprintRefs
            custom_refs = BlueprintRefs(
                apis=task.context_requirements.related_apis,
                entities=task.context_requirements.related_entities,
                modules=task.context_requirements.related_modules
            )
            context["blueprint_slice"] = self.context_agent.get_blueprint_slice(custom_refs)
        else:
            # 降级方案：使用原有逻辑
            context["blueprint_slice"] = self.context_agent.get_blueprint_slice(task.blueprint_refs)
            
            # 使用 ProjectContext 获取依赖文件的完整内容
            if self.project_context and task.dependencies:
                context["dependency_context"] = self.project_context.build_dependency_context(
                    task.dependencies,
                    max_lines_per_file=200
                )
        
        # 降级方案：使用旧的摘要方式
        if not context["dependency_context"] and task.dependencies:
            context["dependencies"] = self.context_agent.get_dependency_snippets(task.dependencies)

        # 获取技术规范
        context["conventions"] = self.context_agent.get_project_conventions()

        # 获取项目信息
        context["project"] = self.context_agent.blueprint.project.model_dump()

        return context

    def _create_file(self, task: Task, context: Dict[str, Any]) -> CodePatch:
        """创建新文件

        Args:
            task: 任务定义
            context: 任务上下文

        Returns:
            代码补丁对象
        """
        system_prompt = self._build_system_prompt(context)
        user_message = self._build_create_message(task, context)

        # 调用 LLM 生成代码
        code_content = self.llm_client.chat(
            system_prompt=system_prompt,
            user_message=user_message,
            temperature=0.3,
            max_tokens=4000,
        )

        # 清理代码内容（去除可能的 markdown 标记）
        code_content = self._clean_code_content(code_content)

        return CodePatch(
            task_id=task.task_id,
            file_path=task.file_path,
            operation="create",
            patch_type="full_content",
            new_content=code_content,
        )

    def _update_file(self, task: Task, context: Dict[str, Any]) -> CodePatch:
        """更新现有文件

        Args:
            task: 任务定义
            context: 任务上下文

        Returns:
            代码补丁对象
        """
        system_prompt = self._build_system_prompt(context)
        user_message = self._build_update_message(task, context)

        # 调用 LLM 生成代码
        code_content = self.llm_client.chat(
            system_prompt=system_prompt,
            user_message=user_message,
            temperature=0.3,
            max_tokens=4000,
        )

        # 清理代码内容
        code_content = self._clean_code_content(code_content)

        # 简化处理：直接替换整个文件内容
        # 更复杂的实现可以生成 unified diff
        return CodePatch(
            task_id=task.task_id,
            file_path=task.file_path,
            operation="update",
            patch_type="full_content",
            new_content=code_content,
        )

    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """构建系统提示

        Args:
            context: 任务上下文

        Returns:
            系统提示字符串
        """
        project = context["project"]
        conventions = context["conventions"]
        app_entry = conventions.get('app_entry', {})

        prompt = f"""你是一个专业的 {project['language']} 开发工程师，精通 {project['framework']} 框架。

你的任务是根据 Blueprint 定义和项目规范，生成高质量的代码。

## 项目信息
- 项目名称: {project['display_name']}
- 语言: {project['language']}
- 框架: {project['framework']}

## 技术规范
- API 风格: {conventions.get('api_style', 'rest')}
- 错误处理: {conventions.get('error_wrapper', 'standard_result')}
- 日志格式: {conventions.get('logging', 'json_structured')}
- 测试框架: {conventions.get('test_framework', 'pytest')}

## ⚠️ 架构约定（必须严格遵守）

**重要**：项目所有架构约定以 Blueprint JSON 为唯一来源。

### 应用入口规范
- 入口模式: {app_entry.get('pattern', 'factory')}
- 工厂函数名: {app_entry.get('factory_name', 'create_app')}
- 入口文件: {app_entry.get('entry_file', 'app/main.py')}
- 应用变量名: {app_entry.get('app_variable', 'app')}

### Schema 命名规范
{self._build_schema_naming_rules(conventions)}

### 严格规则
1. **不得**创建与 Blueprint 冲突的入口方式
2. **不得**直接实例化应用对象（如 `app = FastAPI()`）除非在工厂函数内部
3. **不得**修改已存在的入口文件结构，只能在标记的 TODO 位置添加功能
4. 如果当前代码文件与 Blueprint 冲突，**必须修改代码以符合 Blueprint**，而不是修改架构
5. 在入口文件中添加功能时，只在注释标记的位置添加，不要重写整个文件
6. **必须严格遵守 Schema 命名规范**，不得自行编造类名

## 代码要求
1. 遵循语言和框架的最佳实践
2. 代码清晰、可维护，有适当的注释
3. **严格按照 Blueprint 中的 API 定义实现接口**
4. **严格按照 Blueprint 中的实体定义创建数据模型**
5. **严格遵守上述架构约定**
6. 使用类型注解（如果语言支持）
7. 包含必要的错误处理
8. 遵循项目的技术规范
9. 只返回纯代码，不要包含任何 markdown 标记或其他解释

请直接输出代码内容，不要用 ``` 包裹。"""

        return prompt

    def _build_schema_naming_rules(self, conventions: Dict[str, Any]) -> str:
        """构建 Schema 命名规则说明

        Args:
            conventions: 技术规范

        Returns:
            Schema 命名规则字符串
        """
        schema_conventions = conventions.get('schemas', {})
        entities = schema_conventions.get('entities', {})
        
        if not entities:
            return "- 暂无 Schema 命名规范，请根据项目约定合理命名"
        
        rules = []
        rules.append("**重要**：必须使用以下精确的类名，不得修改或创建新的变体：\n")
        
        for entity_name, schema_def in entities.items():
            rules.append(f"#### {entity_name} 实体的 Schema 类名")
            rules.append(f"- 模块路径: `{schema_def.get('module', 'N/A')}`")
            
            if schema_def.get('base'):
                rules.append(f"- 基础类: `{schema_def['base']}`")
            
            if schema_def.get('create'):
                create_info = schema_def['create']
                if create_info.get('request'):
                    rules.append(f"- 创建请求: `{create_info['request']}`")
                if create_info.get('response'):
                    rules.append(f"- 创建响应: `{create_info['response']}`")
            
            if schema_def.get('update'):
                update_info = schema_def['update']
                if update_info.get('request'):
                    rules.append(f"- 更新请求: `{update_info['request']}`")
                if update_info.get('response'):
                    rules.append(f"- 更新响应: `{update_info['response']}`")
            
            if schema_def.get('read'):
                rules.append(f"- 读取响应: `{schema_def['read']}`")
            
            if schema_def.get('list'):
                list_info = schema_def['list']
                if list_info.get('response'):
                    rules.append(f"- 列表响应: `{list_info['response']}`")
            
            if schema_def.get('delete'):
                delete_info = schema_def['delete']
                if delete_info.get('response'):
                    rules.append(f"- 删除响应: `{delete_info['response']}`")
            
            rules.append("")  # 空行
        
        rules.append("**禁止行为**：")
        rules.append("- 不得创建上述列表之外的 Schema 类")
        rules.append("- 不得修改类名（如将 `TaskCreate` 改为 `TaskCreateRequest`）")
        rules.append("- 如发现命名不合理，在注释中说明，但不要改动实际类名")
        
        return "\n".join(rules)

    def _build_create_message(self, task: Task, context: Dict[str, Any]) -> str:
        """构建创建文件的消息

        Args:
            task: 任务定义
            context: 任务上下文

        Returns:
            用户消息字符串
        """
        parts = [f"请创建文件: {task.file_path}\n"]
        parts.append(f"目的: {task.purpose}\n")
        
        # ✅ 添加上下文需求说明
        if context.get("context_summary"):
            parts.append(f"\n上下文说明: {context['context_summary']}\n")

        # Blueprint 信息
        blueprint_slice = context["blueprint_slice"]
        if blueprint_slice.get("apis"):
            parts.append("\n## 需要实现的 API:")
            for api in blueprint_slice["apis"]:
                parts.append(f"\n### {api['name']}")
                parts.append(f"- 方法: {api['method']}")
                parts.append(f"- 路径: {api['path']}")
                parts.append(f"- 描述: {api['description']}")

                if api.get("request"):
                    parts.append("- 请求参数:")
                    for field in api["request"]["fields"]:
                        req_flag = "必填" if field.get("required", True) else "可选"
                        parts.append(f"  - {field['name']}: {field['type']} ({req_flag})")

                if api.get("response"):
                    parts.append("- 响应字段:")
                    for field in api["response"]["fields"]:
                        parts.append(f"  - {field['name']}: {field['type']}")

        if blueprint_slice.get("entities"):
            parts.append("\n## 需要定义的实体:")
            for entity in blueprint_slice["entities"]:
                parts.append(f"\n### {entity['name']}")
                if entity.get("description"):
                    parts.append(f"描述: {entity['description']}")
                parts.append("字段:")
                for field in entity["fields"]:
                    req_flag = "必填" if field.get("required", True) else "可选"
                    parts.append(f"  - {field['name']}: {field['type']} ({req_flag})")

        # ✅ 优先使用 ProjectContext 提供的完整依赖文件内容
        if context.get("dependency_context"):
            parts.append(f"\n{context['dependency_context']}")
        # 降级方案：使用旧的摘要方式
        elif context["dependencies"]:
            parts.append("\n## 依赖文件信息:")
            for dep_path, snippet in context["dependencies"].items():
                parts.append(f"\n{snippet}")

        parts.append("\n请根据以上信息生成完整的代码文件。")

        return "\n".join(parts)

    def _build_update_message(self, task: Task, context: Dict[str, Any]) -> str:
        """构建更新文件的消息

        Args:
            task: 任务定义
            context: 任务上下文

        Returns:
            用户消息字符串
        """
        parts = [f"请更新文件: {task.file_path}\n"]
        parts.append(f"目的: {task.purpose}\n")

        # 当前文件内容
        if context["file_content"]:
            parts.append("\n## 当前文件内容:")
            parts.append("```")
            parts.append(context["file_content"])
            parts.append("```\n")

        # Blueprint 信息（同创建）
        parts.append(self._build_create_message(task, context))

        parts.append("\n请在保持现有代码结构的基础上，根据 Blueprint 更新代码。")

        return "\n".join(parts)

    def _clean_code_content(self, content: str) -> str:
        """清理代码内容

        Args:
            content: 原始内容

        Returns:
            清理后的内容
        """
        # 去除可能的 markdown 代码块标记
        import re

        # 移除开头的代码块标记
        content = re.sub(r"^```[\w]*\n", "", content)
        # 移除结尾的代码块标记
        content = re.sub(r"\n```$", "", content)

        return content.strip()

