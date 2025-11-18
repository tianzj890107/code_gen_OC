"""Markdown 解析器测试"""

import pytest

from codegen.utils.markdown_parser import MarkdownParser


def test_parse_simple_markdown():
    """测试解析简单的 Markdown"""
    markdown_text = """# 标题1

这是内容1

## 标题2

这是内容2

### 标题3

这是内容3
"""

    parser = MarkdownParser(markdown_text)
    sections = parser.parse()

    assert len(sections) == 1
    assert sections[0].title == "标题1"
    assert len(sections[0].subsections) == 1
    assert sections[0].subsections[0].title == "标题2"


def test_extract_lists():
    """测试提取列表"""
    content = """
- 项目1
- 项目2
- 项目3

1. 有序项1
2. 有序项2
"""

    parser = MarkdownParser("")
    items = parser.extract_lists(content)

    assert len(items) == 5
    assert "项目1" in items
    assert "有序项1" in items


def test_extract_code_blocks():
    """测试提取代码块"""
    content = """
```python
def test():
    pass
```

```javascript
function test() {}
```
"""

    parser = MarkdownParser("")
    code_blocks = parser.extract_code_blocks(content)

    assert len(code_blocks) == 2
    assert code_blocks[0]["language"] == "python"
    assert code_blocks[1]["language"] == "javascript"

