"""Markdown 文档解析器"""

import re
from typing import Any, Dict, List, Optional

import markdown
from markdown.extensions.toc import TocExtension


class Section:
    """文档章节"""

    def __init__(self, level: int, title: str, content: str):
        self.level = level
        self.title = title
        self.content = content
        self.subsections: List[Section] = []

    def __repr__(self) -> str:
        return f"Section(level={self.level}, title='{self.title}')"


class MarkdownParser:
    """Markdown 文档解析器"""

    def __init__(self, markdown_text: str):
        """初始化解析器

        Args:
            markdown_text: Markdown 格式的文本
        """
        self.markdown_text = markdown_text
        self.sections: List[Section] = []

    def parse(self) -> List[Section]:
        """解析 Markdown 文档，提取章节结构

        Returns:
            章节列表
        """
        lines = self.markdown_text.split("\n")
        current_sections: Dict[int, Section] = {}
        current_content: List[str] = []
        current_level = 0
        current_title = ""

        for line in lines:
            # 检查是否是标题行
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)

            if heading_match:
                # 保存之前的内容
                if current_level > 0:
                    section = Section(current_level, current_title, "\n".join(current_content))
                    self._add_section(section, current_sections)

                # 开始新的章节
                current_level = len(heading_match.group(1))
                current_title = heading_match.group(2).strip()
                current_content = []
            else:
                # 累积内容
                current_content.append(line)

        # 保存最后一个章节
        if current_level > 0:
            section = Section(current_level, current_title, "\n".join(current_content))
            self._add_section(section, current_sections)

        # 返回顶级章节
        return self.sections

    def _add_section(self, section: Section, current_sections: Dict[int, Section]) -> None:
        """添加章节到层级结构中

        Args:
            section: 要添加的章节
            current_sections: 当前各级别的章节字典
        """
        if section.level == 1:
            self.sections.append(section)
        else:
            # 找到父章节
            parent_level = section.level - 1
            while parent_level > 0 and parent_level not in current_sections:
                parent_level -= 1

            if parent_level > 0 and parent_level in current_sections:
                current_sections[parent_level].subsections.append(section)
            else:
                self.sections.append(section)

        current_sections[section.level] = section

    def get_section_by_title(self, title: str) -> Optional[Section]:
        """根据标题查找章节

        Args:
            title: 章节标题（支持部分匹配）

        Returns:
            找到的章节，如果没找到则返回 None
        """

        def search_sections(sections: List[Section]) -> Optional[Section]:
            for section in sections:
                if title.lower() in section.title.lower():
                    return section
                result = search_sections(section.subsections)
                if result:
                    return result
            return None

        return search_sections(self.sections)

    def extract_lists(self, content: str) -> List[str]:
        """从内容中提取列表项

        Args:
            content: 文本内容

        Returns:
            列表项列表
        """
        items = []
        lines = content.split("\n")

        for line in lines:
            # 匹配无序列表 (-, *, +) 和有序列表 (1., 2., 等)
            match = re.match(r"^\s*[-*+]\s+(.+)$", line) or re.match(r"^\s*\d+\.\s+(.+)$", line)
            if match:
                items.append(match.group(1).strip())

        return items

    def extract_code_blocks(self, content: str) -> List[Dict[str, str]]:
        """从内容中提取代码块

        Args:
            content: 文本内容

        Returns:
            代码块列表，每个代码块包含 language 和 code
        """
        code_blocks = []
        pattern = r"```(\w*)\n(.*?)```"
        matches = re.findall(pattern, content, re.DOTALL)

        for language, code in matches:
            code_blocks.append({"language": language or "text", "code": code.strip()})

        return code_blocks

    def to_dict(self) -> Dict[str, Any]:
        """将解析结果转换为字典

        Returns:
            包含章节结构的字典
        """

        def section_to_dict(section: Section) -> Dict[str, Any]:
            return {
                "level": section.level,
                "title": section.title,
                "content": section.content,
                "subsections": [section_to_dict(sub) for sub in section.subsections],
            }

        return {"sections": [section_to_dict(section) for section in self.sections]}

