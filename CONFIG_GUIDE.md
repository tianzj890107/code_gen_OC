# 配置指南

本文档详细说明如何配置 Multi-Agent 代码生成系统的大模型参数。

## 配置文件位置

所有配置通过 `.env` 文件进行管理。

```bash
# 创建配置文件
cp .env.example .env  # Linux/Mac
copy .env.example .env  # Windows

# 编辑配置文件
vim .env  # 或使用您喜欢的编辑器
```

## 配置层级

系统支持**三层配置**，优先级从高到低：

1. **Agent 专属配置** - 为特定 Agent 配置独立的大模型
2. **默认 LLM 配置** - 全局默认的模型和提供商
3. **系统默认值** - 代码中的硬编码默认值

## 基础配置

### 1. LLM 提供商和 API Key

```env
# ========== LLM 提供商选择 ==========
# 可选值: openai, anthropic
LLM_PROVIDER=openai

# ========== API Keys ==========
# OpenAI API Key
OPENAI_API_KEY=sk-your-openai-api-key-here

# Anthropic API Key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here
```

### 2. 默认模型配置

```env
# ========== 默认模型 ==========
# OpenAI 模型（当 LLM_PROVIDER=openai 时使用）
OPENAI_MODEL=gpt-4-turbo-preview

# Anthropic 模型（当 LLM_PROVIDER=anthropic 时使用）
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

**可用的模型选项**：

#### OpenAI 模型
- `gpt-4-turbo-preview` - 最新 GPT-4 Turbo（推荐）
- `gpt-4` - GPT-4 标准版
- `gpt-4-32k` - GPT-4 32k 上下文
- `gpt-3.5-turbo` - 更快更便宜的选择
- `gpt-3.5-turbo-16k` - 16k 上下文版本

#### Anthropic 模型
- `claude-3-5-sonnet-20241022` - Claude 3.5 Sonnet（推荐）
- `claude-3-opus-20240229` - Claude 3 Opus（最强）
- `claude-3-sonnet-20240229` - Claude 3 Sonnet
- `claude-3-haiku-20240307` - Claude 3 Haiku（最快）

### 3. 默认参数配置

```env
# ========== 默认 LLM 参数 ==========
# 温度参数 (0.0-1.0)
# 较低值 = 更确定性，较高值 = 更有创造性
DEFAULT_TEMPERATURE=0.7

# 最大 token 数
DEFAULT_MAX_TOKENS=4000
```

## Agent 专属配置

### 配置独立的 Agent

每个 Agent 都可以配置自己的大模型参数：

```env
# ========== Doc2Blueprint Agent 配置 ==========
# 文档解析 Agent，需要较强的理解能力
DOC2BLUEPRINT_PROVIDER=openai
DOC2BLUEPRINT_MODEL=gpt-4-turbo-preview
DOC2BLUEPRINT_TEMPERATURE=0.3
DOC2BLUEPRINT_MAX_TOKENS=4000

# ========== Architect Agent 配置 ==========
# 架构规划 Agent，需要逻辑推理能力
ARCHITECT_PROVIDER=openai
ARCHITECT_MODEL=gpt-4-turbo-preview
ARCHITECT_TEMPERATURE=0.3
ARCHITECT_MAX_TOKENS=4000

# ========== CodeGen Agent 配置 ==========
# 代码生成 Agent，需要精确的代码生成能力
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2
CODEGEN_MAX_TOKENS=4000
```

### 配置说明

| Agent | 作用 | 推荐温度 | 推荐模型 |
|-------|------|----------|----------|
| `DOC2BLUEPRINT` | 文档解析，提取结构化信息 | 0.2-0.3 | GPT-4 / Claude-3.5-Sonnet |
| `ARCHITECT` | 任务规划，分析差异 | 0.3-0.4 | GPT-4 / Claude-3.5-Sonnet |
| `CODEGEN` | 代码生成 | 0.1-0.3 | GPT-4 / Claude-3.5-Sonnet |

### 配置变量格式

每个 Agent 支持 4 个配置变量：

```
{AGENT_NAME}_PROVIDER     # LLM 提供商 (openai/anthropic)
{AGENT_NAME}_MODEL        # 模型名称
{AGENT_NAME}_TEMPERATURE  # 温度参数 (0.0-1.0)
{AGENT_NAME}_MAX_TOKENS   # 最大 token 数
```

支持的 Agent 名称：
- `DOC2BLUEPRINT`
- `ARCHITECT`
- `CODEGEN`

## 完整配置示例

### 示例 1: 全部使用 OpenAI

```env
# 基础配置
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4-turbo-preview

# 默认参数
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000

# 所有 Agent 都使用默认配置（可选，不配置则使用默认值）
```

### 示例 2: 全部使用 Anthropic

```env
# 基础配置
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# 默认参数
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000
```

### 示例 3: 混合使用（推荐）

```env
# 基础配置
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# 默认配置
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000

# Doc2Blueprint: 使用 GPT-4，较低温度确保准确性
DOC2BLUEPRINT_PROVIDER=openai
DOC2BLUEPRINT_MODEL=gpt-4-turbo-preview
DOC2BLUEPRINT_TEMPERATURE=0.3

# Architect: 使用 GPT-4，中等温度平衡创造性和准确性
ARCHITECT_PROVIDER=openai
ARCHITECT_MODEL=gpt-4-turbo-preview
ARCHITECT_TEMPERATURE=0.4

# CodeGen: 使用 Claude，非常低温度确保代码准确性
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2
CODEGEN_MAX_TOKENS=4000
```

### 示例 4: 成本优化配置

```env
# 基础配置
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key

# 使用 GPT-3.5 降低成本
OPENAI_MODEL=gpt-3.5-turbo-16k
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=3000

# 只在关键 Agent 使用 GPT-4
CODEGEN_PROVIDER=openai
CODEGEN_MODEL=gpt-4-turbo-preview
CODEGEN_TEMPERATURE=0.2
```

## 温度参数调优

### Temperature 说明

- **0.0 - 0.2**: 极度确定性
  - 适用于：代码生成、精确的结构化输出
  - 优点：结果一致、准确
  - 缺点：缺乏创造性

- **0.3 - 0.5**: 平衡模式
  - 适用于：任务规划、架构设计
  - 优点：既准确又有一定灵活性
  - 缺点：结果可能略有变化

- **0.6 - 0.8**: 创造性模式
  - 适用于：创意生成、多样化输出
  - 优点：输出多样、有创意
  - 缺点：准确性可能下降

- **0.9 - 1.0**: 高度随机
  - 一般不推荐使用
  - 输出不可预测

### 推荐配置

```env
# 代码生成要准确
CODEGEN_TEMPERATURE=0.2

# 架构规划要平衡
ARCHITECT_TEMPERATURE=0.3-0.4

# 文档解析要准确
DOC2BLUEPRINT_TEMPERATURE=0.3
```

## 验证配置

### 查看当前配置

运行任何命令时，系统会显示使用的配置：

```bash
python -m codegen.cli run examples/project_plan.md -t ./workspace
```

输出示例：
```
阶段 1: Doc2Blueprint
==================================================
Doc2Blueprint Agent: openai / gpt-4-turbo-preview (temp: 0.3)

阶段 2: Multi-Agent 代码生成
==================================================
  Architect Agent: openai / gpt-4-turbo-preview (temp: 0.4)
  CodeGen Agent: anthropic / claude-3-5-sonnet-20241022 (temp: 0.2)
```

### 测试配置

创建一个测试脚本：

```python
from codegen.config import config
from codegen.utils.llm_client import LLMClient

# 查看默认配置
print(f"默认提供商: {config.LLM_PROVIDER}")
print(f"默认温度: {config.DEFAULT_TEMPERATURE}")

# 测试 Agent 配置
doc2blueprint_client = LLMClient.from_agent_config("doc2blueprint")
print(f"Doc2Blueprint: {doc2blueprint_client.provider} / {doc2blueprint_client.model}")

architect_client = LLMClient.from_agent_config("architect")
print(f"Architect: {architect_client.provider} / {architect_client.model}")

codegen_client = LLMClient.from_agent_config("codegen")
print(f"CodeGen: {codegen_client.provider} / {codegen_client.model}")
```

## 常见问题

### Q1: 如何只配置某个 Agent？

只设置需要特殊配置的 Agent，其他使用默认配置：

```env
# 只配置代码生成 Agent
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2
```

### Q2: 配置不生效怎么办？

1. 检查 `.env` 文件是否在项目根目录
2. 确认环境变量名称拼写正确
3. 重启应用（重新运行命令）
4. 检查是否有语法错误（如多余空格）

### Q3: 如何临时覆盖配置？

可以通过环境变量临时覆盖：

```bash
# Linux/Mac
CODEGEN_TEMPERATURE=0.1 python -m codegen.cli run examples/project_plan.md

# Windows PowerShell
$env:CODEGEN_TEMPERATURE="0.1"
python -m codegen.cli run examples/project_plan.md
```

### Q4: 如何降低成本？

1. 使用更便宜的模型（GPT-3.5 而不是 GPT-4）
2. 降低 MAX_TOKENS 限制
3. 只在关键 Agent 使用高级模型

```env
# 成本优化示例
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2000

# 大部分使用 GPT-3.5
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-3.5-turbo-16k

# 只有代码生成使用 GPT-4
CODEGEN_MODEL=gpt-4-turbo-preview
```

## 最佳实践

### 1. 开发环境配置

```env
# 快速迭代，降低成本
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-3.5-turbo-16k
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=3000
```

### 2. 生产环境配置

```env
# 追求质量，使用最好的模型
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4-turbo-preview
DEFAULT_TEMPERATURE=0.3
DEFAULT_MAX_TOKENS=4000

# 代码生成使用 Claude 3.5
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2
```

### 3. 混合策略

```env
# 规划阶段使用 GPT-4
DOC2BLUEPRINT_PROVIDER=openai
DOC2BLUEPRINT_MODEL=gpt-4-turbo-preview
ARCHITECT_PROVIDER=openai
ARCHITECT_MODEL=gpt-4-turbo-preview

# 代码生成使用 Claude（通常代码质量更好）
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2
```

## 配置模板

将以下内容复制到您的 `.env` 文件：

```env
# ========================================
# Multi-Agent 代码生成系统 - 配置文件
# ========================================

# ========== 基础 LLM 配置 ==========
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-key-here
ANTHROPIC_API_KEY=your-anthropic-key-here

# ========== 默认模型 ==========
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# ========== 默认参数 ==========
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000

# ========== Agent 专属配置（可选）==========
# 不配置则使用默认值

# Doc2Blueprint Agent
#DOC2BLUEPRINT_PROVIDER=openai
#DOC2BLUEPRINT_MODEL=gpt-4-turbo-preview
#DOC2BLUEPRINT_TEMPERATURE=0.3
#DOC2BLUEPRINT_MAX_TOKENS=4000

# Architect Agent
#ARCHITECT_PROVIDER=openai
#ARCHITECT_MODEL=gpt-4-turbo-preview
#ARCHITECT_TEMPERATURE=0.4
#ARCHITECT_MAX_TOKENS=4000

# CodeGen Agent
#CODEGEN_PROVIDER=anthropic
#CODEGEN_MODEL=claude-3-5-sonnet-20241022
#CODEGEN_TEMPERATURE=0.2
#CODEGEN_MAX_TOKENS=4000

# ========== 项目路径配置 ==========
PROJECT_ROOT=./workspace
BLUEPRINT_OUTPUT=./output/blueprint.json
```

## 相关文档

- [README.md](README.md) - 项目概览
- [INSTALLATION.md](INSTALLATION.md) - 安装指南
- [examples/quickstart.md](examples/quickstart.md) - 快速开始

---

**提示**: 修改配置后需要重新运行命令才能生效。

