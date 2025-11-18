"""Doc2Blueprint Agent - 将 Markdown 文档转换为 Blueprint"""

import json
from pathlib import Path
from typing import Dict, Any

from pydantic import ValidationError

from codegen.models.blueprint import Blueprint
from codegen.utils.llm_client import LLMClient
from codegen.utils.markdown_parser import MarkdownParser


class Doc2BlueprintAgent:
    """Doc2Blueprint Agent - 负责将项目方案文档转换为结构化 Blueprint"""

    def __init__(self, llm_client: LLMClient):
        """初始化 Agent

        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client

    def convert(self, markdown_path: Path) -> Blueprint:
        """将 Markdown 文档转换为 Blueprint

        Args:
            markdown_path: Markdown 文件路径

        Returns:
            Blueprint 对象
        """
        # 读取 Markdown 文件
        with open(markdown_path, "r", encoding="utf-8") as f:
            markdown_text = f.read()

        # 解析 Markdown 结构
        parser = MarkdownParser(markdown_text)
        sections = parser.parse()

        # 构建上下文
        context = self._build_context(sections, parser)

        # 生成 Blueprint JSON
        blueprint_json = self._generate_blueprint_json(context)

        # 验证并修正
        blueprint = self._validate_and_fix(blueprint_json)

        return blueprint

    def _build_context(self, sections: list, parser: MarkdownParser) -> str:
        """构建 LLM 的上下文

        Args:
            sections: 解析出的章节列表
            parser: Markdown 解析器

        Returns:
            格式化的上下文字符串
        """
        context_parts = []

        for section in sections:
            context_parts.append(f"\n## {section.title}\n")
            context_parts.append(section.content)

            # 递归处理子章节
            if section.subsections:
                context_parts.extend(self._format_subsections(section.subsections))

        return "\n".join(context_parts)

    def _format_subsections(self, subsections: list, indent: int = 1) -> list:
        """格式化子章节

        Args:
            subsections: 子章节列表
            indent: 缩进级别

        Returns:
            格式化的章节字符串列表
        """
        parts = []
        for subsection in subsections:
            prefix = "#" * (subsection.level + 1)
            parts.append(f"\n{prefix} {subsection.title}\n")
            parts.append(subsection.content)

            if subsection.subsections:
                parts.extend(self._format_subsections(subsection.subsections, indent + 1))

        return parts

    def _generate_blueprint_json(self, context: str) -> Dict[str, Any]:
        """使用 LLM 生成 Blueprint JSON

        Args:
            context: 文档内容上下文

        Returns:
            Blueprint JSON 字典
        """
        system_prompt = """你是一个专业的软件架构分析专家。你的任务是分析项目方案文档，并提取关键信息生成结构化的 Blueprint JSON。

Blueprint JSON 必须严格遵循以下格式：

{
  "project": {
    "name": "项目名称（kebab-case）",
    "display_name": "项目显示名称（中文）",
    "language": "编程语言（如：python, javascript, java等）",
    "framework": "使用的框架（如：fastapi, express, spring等）",
    "description": "项目简短描述"
  },
  "modules": [
    {
      "name": "模块名称（snake_case）",
      "description": "模块描述"
    }
  ],
  "apis": [
    {
      "name": "api_name",
      "description": "API描述",
      "module": "所属模块名称",
      "method": "GET|POST|PUT|DELETE|PATCH",
      "path": "/api/path",
      "request": {
        "fields": [
          {
            "name": "字段名",
            "type": "字段类型",
            "description": "字段描述",
            "required": true
          }
        ]
      },
      "response": {
        "fields": [
          {
            "name": "字段名",
            "type": "字段类型",
            "description": "字段描述",
            "required": true
          }
        ]
      }
    }
  ],
  "entities": [
    {
      "name": "实体名称（PascalCase）",
      "description": "实体描述",
      "fields": [
        {
          "name": "字段名",
          "type": "字段类型",
          "description": "字段描述",
          "required": true
        }
      ]
    }
  ],
  "conventions": {
    "api_style": "rest|rpc|graphql",
    "error_wrapper": "standard_result|custom",
    "logging": "json_structured|plain",
    "test_framework": "pytest|jest|junit等"
  }
}

注意事项：
1. 仔细阅读文档，提取所有模块、API、实体信息
2. API 的 method 必须是大写的 HTTP 方法
3. 如果文档中没有明确说明某些字段，请根据常见实践合理推断
4. 确保所有名称遵循对应的命名规范
5. 只返回 JSON，不要包含其他任何解释性文字
"""

        user_message = f"""请分析以下项目方案文档，并生成符合规范的 Blueprint JSON：

{context}

请仔细提取文档中的所有关键信息，生成完整的 Blueprint JSON。"""

        try:
            blueprint_json = self.llm_client.chat_with_json_response(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
                max_tokens=4000,
            )
            return blueprint_json
        except Exception as e:
            raise ValueError(f"生成 Blueprint JSON 失败: {e}")

    def _validate_and_fix(self, blueprint_json: Dict[str, Any], max_retries: int = 3) -> Blueprint:
        """验证并修正 Blueprint JSON

        Args:
            blueprint_json: Blueprint JSON 字典
            max_retries: 最大重试次数

        Returns:
            验证通过的 Blueprint 对象
        """
        for attempt in range(max_retries):
            try:
                # 尝试验证
                blueprint = Blueprint(**blueprint_json)
                return blueprint
            except ValidationError as e:
                if attempt == max_retries - 1:
                    raise ValueError(f"Blueprint 验证失败，已达最大重试次数: {e}")

                # 构建修正请求
                error_message = str(e)
                blueprint_json = self._fix_blueprint_with_llm(blueprint_json, error_message)

        raise ValueError("无法生成有效的 Blueprint")

    def _fix_blueprint_with_llm(
        self, blueprint_json: Dict[str, Any], error_message: str
    ) -> Dict[str, Any]:
        """使用 LLM 修正 Blueprint

        Args:
            blueprint_json: 当前的 Blueprint JSON
            error_message: 验证错误信息

        Returns:
            修正后的 Blueprint JSON
        """
        system_prompt = """你是一个 JSON 数据修正专家。你的任务是根据错误信息修正 Blueprint JSON，使其符合 Pydantic 模型的验证要求。

只返回修正后的完整 JSON，不要包含任何解释。"""

        user_message = f"""当前的 Blueprint JSON 验证失败，错误信息如下：

{error_message}

当前的 JSON：
{json.dumps(blueprint_json, indent=2, ensure_ascii=False)}

请修正 JSON 使其符合验证要求。注意：
1. 补充缺失的必填字段
2. 修正字段类型错误
3. 确保枚举值符合要求（如 HTTP method 必须是大写）
4. 保持原有的正确数据不变

请返回修正后的完整 JSON："""

        try:
            fixed_json = self.llm_client.chat_with_json_response(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.2,
                max_tokens=4000,
            )
            return fixed_json
        except Exception as e:
            raise ValueError(f"修正 Blueprint JSON 失败: {e}")

