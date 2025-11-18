"""Architect Agent - 架构规划和任务拆解"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from codegen.models.blueprint import Blueprint, ContextRequirement, Plan, Task
from codegen.utils.llm_client import LLMClient
from codegen.agents.context import ContextAgent


class ArchitectAgent:
    """Architect Agent - 负责分析 Blueprint 和现有代码，规划任务"""

    def __init__(self, llm_client: LLMClient, context_agent: ContextAgent):
        """初始化 Architect Agent

        Args:
            llm_client: LLM 客户端
            context_agent: 上下文管理 Agent
        """
        self.llm_client = llm_client
        self.context_agent = context_agent

    def create_plan(self) -> Plan:
        """创建任务规划

        Returns:
            任务规划对象
        """
        # 获取 Blueprint 和项目结构
        blueprint = self.context_agent.blueprint
        project_structure = self.context_agent.get_project_structure()

        # 构建分析上下文
        context = self._build_analysis_context(blueprint, project_structure)

        # 使用 LLM 生成规划
        plan_json = self._generate_plan_with_llm(context)

        # 验证并创建 Plan 对象
        plan = Plan(**plan_json)
        
        # ✅ 为每个任务确定所需的精确上下文
        plan = self._enrich_tasks_with_context_requirements(plan, blueprint)
        
        return plan

    def _build_analysis_context(
        self, blueprint: Blueprint, project_structure: Dict[str, Any]
    ) -> str:
        """构建分析上下文

        Args:
            blueprint: Blueprint 对象
            project_structure: 项目结构字典

        Returns:
            格式化的上下文字符串
        """
        context_parts = []

        # Blueprint 信息
        context_parts.append("# Blueprint 信息\n")
        context_parts.append(f"项目名称: {blueprint.project.display_name}")
        context_parts.append(f"语言: {blueprint.project.language}")
        context_parts.append(f"框架: {blueprint.project.framework}\n")

        # 模块列表
        context_parts.append("\n## 模块列表:")
        for module in blueprint.modules:
            context_parts.append(f"  - {module.name}: {module.description}")

        # API 列表
        context_parts.append("\n## API 列表:")
        for api in blueprint.apis:
            context_parts.append(f"  - {api.name} ({api.method} {api.path})")
            context_parts.append(f"    模块: {api.module}")
            context_parts.append(f"    描述: {api.description}")

        # 实体列表
        context_parts.append("\n## 实体列表:")
        for entity in blueprint.entities:
            context_parts.append(f"  - {entity.name}")
            context_parts.append(f"    字段: {', '.join([f.name for f in entity.fields])}")

        # 项目现状
        context_parts.append("\n# 项目现状\n")
        context_parts.append(f"现有文件数: {project_structure['total_files']}")
        context_parts.append(f"现有类: {project_structure['total_classes']}")
        context_parts.append(f"现有函数: {project_structure['total_functions']}\n")

        if project_structure["files"]:
            context_parts.append("现有文件:")
            for file_path, file_info in project_structure["files"].items():
                context_parts.append(f"  - {file_path}")
                if file_info["classes"]:
                    context_parts.append(
                        f"    类: {', '.join([c['name'] for c in file_info['classes']])}"
                    )
                if file_info["functions"]:
                    context_parts.append(
                        f"    函数: {', '.join([f['name'] for f in file_info['functions']])}"
                    )

        return "\n".join(context_parts)

    def _generate_plan_with_llm(self, context: str) -> Dict[str, Any]:
        """使用 LLM 生成任务规划

        Args:
            context: 分析上下文

        Returns:
            任务规划 JSON 字典
        """
        system_prompt = """你是一个资深的软件架构师。你的任务是分析 Blueprint 和现有项目结构，规划出需要创建或修改的文件任务。

任务规划的 JSON 格式：

{
  "plan_id": "唯一的计划ID",
  "summary": "计划的简短摘要",
  "tasks": [
    {
      "task_id": "T1",
      "type": "create_or_update_file",
      "file_path": "文件路径（相对于项目根目录）",
      "purpose": "任务目的说明",
      "blueprint_refs": {
        "apis": ["引用的API名称"],
        "entities": ["引用的实体名称"],
        "modules": ["引用的模块名称"]
      },
      "dependencies": ["依赖的其他文件路径"]
    }
  ]
}

规划原则：
1. 比对 Blueprint 与现有代码，找出缺失或不一致的部分
2. 按照框架的最佳实践组织文件结构
3. 对于 Python + FastAPI 项目，常见结构：
   - app/main.py: 应用入口
   - app/api/: API 路由文件
   - app/models/: 数据模型
   - app/services/: 业务逻辑
   - app/schemas/: Pydantic schemas
4. 合理安排任务依赖关系：先创建基础文件（models），再创建依赖它们的文件（services、api）
5. 每个任务只负责一个文件
6. 明确标注 blueprint_refs，说明该文件需要实现哪些 API 或实体

只返回 JSON，不要包含其他解释。"""

        user_message = f"""请根据以下信息规划任务：

{context}

请生成详细的任务规划，确保：
1. 涵盖 Blueprint 中的所有 API 和实体
2. 按照框架最佳实践组织文件
3. 合理安排依赖关系
4. 每个任务目标明确，便于代码生成"""

        try:
            plan_json = self.llm_client.chat_with_json_response(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
                max_tokens=4000,
            )
            return plan_json
        except Exception as e:
            raise ValueError(f"生成任务规划失败: {e}")

    def _enrich_tasks_with_context_requirements(
        self, plan: Plan, blueprint: Blueprint
    ) -> Plan:
        """为每个任务确定所需的精确上下文
        
        Args:
            plan: 初始任务规划
            blueprint: Blueprint 对象
        
        Returns:
            增强后的任务规划
        """
        for task in plan.tasks:
            # 使用 LLM 确定任务所需的上下文
            context_req = self._determine_task_context(task, blueprint)
            task.context_requirements = context_req
        
        return plan

    def _determine_task_context(
        self, task: Task, blueprint: Blueprint
    ) -> ContextRequirement:
        """使用 LLM 确定单个任务所需的上下文
        
        Args:
            task: 任务对象
            blueprint: Blueprint 对象
        
        Returns:
            上下文需求对象
        """
        system_prompt = """你是一个软件开发专家。你的任务是分析一个代码生成任务，确定它需要哪些上下文信息才能正确完成。

返回 JSON 格式：
{
  "blueprint_sections": ["需要的章节，如: project_info, api_definitions, entity_schemas"],
  "dependency_files": ["需要完整内容的文件列表"],
  "related_apis": ["相关的 API 名称"],
  "related_entities": ["相关的实体名称"],
  "related_modules": ["相关的模块名称"],
  "context_summary": "上下文需求的简要说明"
}

原则：
1. **最小必要原则**：只请求真正需要的上下文，避免浪费 token
2. **依赖文件**：如果任务需要导入或使用其他文件的类/函数，列入 dependency_files
3. **Blueprint 章节**：只请求相关的章节（如实现 API 时需要 API 定义，创建 Schema 时需要实体定义）
4. **相关引用**：明确列出需要实现或引用的 API、实体、模块

只返回 JSON，不要其他解释。"""

        # 构建任务描述
        task_desc = f"""任务信息：
- 文件路径: {task.file_path}
- 目的: {task.purpose}
- 类型: {task.type}
- 依赖文件: {', '.join(task.dependencies) if task.dependencies else '无'}

Blueprint 引用：
- API: {', '.join(task.blueprint_refs.apis) if task.blueprint_refs.apis else '无'}
- 实体: {', '.join(task.blueprint_refs.entities) if task.blueprint_refs.entities else '无'}
- 模块: {', '.join(task.blueprint_refs.modules) if task.blueprint_refs.modules else '无'}

请分析这个任务需要哪些上下文才能正确生成代码。"""

        try:
            context_json = self.llm_client.chat_with_json_response(
                system_prompt=system_prompt,
                user_message=task_desc,
                temperature=0.2,
                max_tokens=1000,
            )
            return ContextRequirement(**context_json)
        except Exception as e:
            # 降级方案：基于任务信息推断上下文
            return ContextRequirement(
                blueprint_sections=["project_info"],
                dependency_files=task.dependencies,
                related_apis=task.blueprint_refs.apis,
                related_entities=task.blueprint_refs.entities,
                related_modules=task.blueprint_refs.modules,
                context_summary=f"自动推断：{task.purpose}"
            )

