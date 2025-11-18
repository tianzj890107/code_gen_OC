# Multi-Agent 代码生成系统

基于多智能体（Multi-Agent）架构的智能代码生成系统，能够将项目需求文档自动转换为可执行代码。

## 系统架构

系统分为两个主要阶段 + 自动文档生成：

### 阶段 A：Doc2Blueprint
将项目方案说明文档（Markdown）转换为结构化的 Blueprint JSON。

### 阶段 B：Multi-Agent 代码生成/修改
基于 Blueprint 和当前仓库结构，通过多个智能体协作完成代码生成：

- **Architect Agent**：分析 Blueprint 和现有代码，规划任务
- **Task Orchestrator**：调度和协调任务执行
- **CodeGen Agent**：生成或修改单个文件的代码
- **Integration Agent**：应用代码补丁并执行校验
- **Context Agent**：管理上下文和项目索引

### 阶段 C：自动文档生成 ✨ 新功能
- **README Generator**：自动生成项目 README.md 文档
  - 📝 包含安装、运行、API 文档等完整说明
  - 🎯 根据实际生成的代码和 Blueprint 智能生成
  - 🚀 让生成的项目开箱即用

## 安装

```bash
# 克隆仓库
git clone <repository_url>
cd code_gen_spec

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入您的 API 密钥
```

## 配置工具

系统提供了便捷的配置工具：

### 配置向导（推荐）

交互式创建配置文件：

```bash
python setup_config.py
```

向导会引导您：
1. 选择 LLM 提供商
2. 输入 API Key
3. 选择模型
4. 配置参数
5. 可选配置各 Agent 专属参数

### 查看当前配置

查看所有 Agent 的配置信息：

```bash
python examples/show_config.py
```

输出示例：
```
┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━┓
┃ Agent              ┃ 提供商      ┃ 模型                          ┃ 温度    ┃ Max Tokens ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━┩
│ Doc2blueprint      │ openai     │ gpt-4-turbo-preview          │ 0.3    │ 4000       │
│ Architect          │ openai     │ gpt-4-turbo-preview          │ 0.4    │ 4000       │
│ Codegen            │ anthropic  │ claude-3-5-sonnet-20241022   │ 0.2    │ 4000       │
└────────────────────┴────────────┴──────────────────────────────┴────────┴────────────┘
```

## 🚀 快速开始

### 最简单的方式：使用生成脚本

**Windows:**
```bash
generate.bat examples\project_plan.md
```

**Linux/Mac:**
```bash
chmod +x generate.sh
./generate.sh examples/project_plan.md
```

### 命令行方式

```bash
# 从 Markdown 文档一键生成完整项目
python -m codegen.cli run <项目方案.md> -t <目标目录>

# 使用自带示例
python -m codegen.cli run examples/project_plan.md -t ./workspace
```

**📖 详细教程**: 查看 **[QUICKSTART.md](QUICKSTART.md)** 获取 5 分钟上手指南。

## 使用方法

### 1. 准备项目方案文档

创建一个 Markdown 格式的项目方案文档（参考 `examples/project_plan.md`），包含：

- 项目背景与目标
- 业务域与模块划分
- 核心用例
- API 设计
- 数据实体
- 技术栈与约束

### 2. 生成 Blueprint

```bash
python -m codegen.cli doc2blueprint examples/project_plan.md -o output/blueprint.json
```

### 3. 生成代码

```bash
python -m codegen.cli generate output/blueprint.json -t ./workspace
```

### 4. 完整流程（一键执行）

```bash
python -m codegen.cli run examples/project_plan.md -t ./workspace
```

## 项目结构

```
code_gen_spec/
├── codegen/                    # 主要代码目录
│   ├── __init__.py
│   ├── cli.py                 # 命令行接口
│   ├── models/                # 数据模型
│   │   ├── __init__.py
│   │   └── blueprint.py       # Blueprint 数据结构
│   ├── agents/                # 各个 Agent 实现
│   │   ├── __init__.py
│   │   ├── doc2blueprint.py   # 文档转 Blueprint
│   │   ├── architect.py       # 架构规划
│   │   ├── codegen.py         # 代码生成
│   │   ├── integration.py     # 集成校验
│   │   └── context.py         # 上下文管理
│   ├── orchestrator/          # 任务编排
│   │   ├── __init__.py
│   │   └── task_orchestrator.py
│   ├── utils/                 # 工具函数
│   │   ├── __init__.py
│   │   ├── llm_client.py      # LLM 客户端
│   │   ├── markdown_parser.py # Markdown 解析
│   │   └── code_analyzer.py   # 代码分析
│   └── config.py              # 配置管理
├── examples/                  # 示例文件
│   └── project_plan.md        # 示例项目方案
├── tests/                     # 测试文件
├── requirements.txt           # 依赖包
├── .env.example              # 环境变量示例
└── README.md                 # 本文件
```

## 配置说明

系统支持灵活的配置方案，可以：
- 为不同 Agent 配置不同的大模型
- 自定义温度（temperature）和 token 限制
- 混合使用 OpenAI 和 Anthropic

### 快速配置

在 `.env` 文件中配置基础参数：

```env
# 选择 LLM 提供商
LLM_PROVIDER=openai  # 或 anthropic

# 配置 API Key
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here

# 默认参数
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000
```

### Agent 专属配置

可以为不同 Agent 配置不同的模型：

```env
# 代码生成使用 Claude（代码质量通常更好）
CODEGEN_PROVIDER=anthropic
CODEGEN_MODEL=claude-3-5-sonnet-20241022
CODEGEN_TEMPERATURE=0.2

# 架构规划使用 GPT-4
ARCHITECT_PROVIDER=openai
ARCHITECT_MODEL=gpt-4-turbo-preview
ARCHITECT_TEMPERATURE=0.4
```

### 详细配置说明

请参考以下文档获取完整的配置指南：
- **[API_KEY_AND_MODEL_SETUP.md](API_KEY_AND_MODEL_SETUP.md)** - API Key 和模型配置（⭐ 必读）
- **[CONFIG_GUIDE.md](CONFIG_GUIDE.md)** - 高级配置选项
- **[QUICK_CONFIG_REFERENCE.md](QUICK_CONFIG_REFERENCE.md)** - 快速参考

### ⚠️ 常见错误

**错误：`Unsupported parameter: 'max_tokens'`**

如果使用新的 OpenAI 模型（如 `gpt-4o`, `o1`）遇到此错误，已修复！请确保：

```env
# 使用正确的模型名称
OPENAI_MODEL=gpt-4o
# 不要使用: gpt-5.1, gpt-4.5 等不存在的模型
```

**有效的 OpenAI 模型**：`gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`, `gpt-4`, `gpt-3.5-turbo`

## 开发

```bash
# 运行测试
pytest

# 代码格式化
black codegen/
isort codegen/

# 类型检查
mypy codegen/
```

## ✨ 新功能

### 自动项目文档生成

系统现在会在代码生成完成后自动创建完整的项目文档：
- 📝 **README.md**：项目介绍、技术栈、API 文档、开发指南
- 📦 **requirements.txt**（Python）：根据框架自动生成完整依赖列表
  - FastAPI 项目：包含 fastapi、uvicorn、sqlalchemy、pytest 等
  - Django 项目：包含 django、djangorestframework 等
  - Flask 项目：包含 flask、flask-sqlalchemy 等
- 📄 **DEPENDENCIES.md**（Node.js/Java）：依赖配置指南

详见：
- **[项目文档生成说明](docs/README_GENERATION.md)** - README 生成详细说明
- **[依赖文件生成说明](REQUIREMENTS_GENERATION.md)** - requirements.txt 生成详细说明

### 🔍 LLM 调用日志记录

系统现在会自动记录所有 LLM 调用的详细信息，方便调试、分析和优化：
- 📊 **完整记录**：输入、输出、参数、耗时、错误信息
- 📝 **双格式**：JSON（便于分析）+ 文本（便于阅读）
- ⚙️ **可配置**：通过环境变量控制是否启用
- 🎯 **用途广泛**：调试、性能分析、成本估算、审计

详见：
- **[LLM 日志记录文档](docs/LLM_LOGGING.md)** - 完整的日志功能说明
- **[日志快速开始](LOGGING_QUICKSTART.md)** - 5 分钟上手指南
- **[日志分析脚本](examples/analyze_logs.py)** - 自动分析日志数据

### AST 解析优化

- ✅ 修复了代码分析器的 AST 解析错误
- ✅ 更安全的类/函数/方法识别逻辑
- ✅ 支持异步函数分析

### 🏗️ 架构一致性改进 2.0

系统新增**六大机制**确保多 Agent 代码生成的架构一致性和命名一致性：

#### 第一层：应用入口一致性

1. **架构规范下沉到 System Prompt** - 所有 CodeGen Agent 都会看到架构约束
2. **EntryPoint Agent 生成骨架** - 统一的入口文件模板（工厂模式）
3. **~~Plan Lock 机制~~** - ❌ 已移除（过于粗暴，替换为智能上下文管理）

#### 第二层：上下文共享和命名一致性 🎯

4. **ProjectContext 上下文中心** ⭐ 新增
   - 实时索引已生成的文件内容
   - 自动提取类名和函数名
   - 将依赖文件**完整内容**注入到 LLM prompt
   - 解决了 Agent 间"看不到"已生成代码的问题
   - 详见 **[ProjectContext 文档](docs/PROJECT_CONTEXT_SYSTEM.md)**

5. **Schema 命名规范** ⭐ 新增
   - 在 Blueprint 中统一定义所有 Schema 类名
   - 强制所有 Agent 使用相同的命名约定
   - 避免 `TaskCreate` vs `TaskCreateRequest` 冲突
   - 详见 **[Schema 命名规范](docs/SCHEMA_NAMING_CONVENTIONS.md)**

6. **一致性检查 Agent** ⭐ 新增
   - 自动检查 import 语句的一致性
   - 验证 Schema 命名是否符合规范
   - 提供详细的修复建议

#### 第三层：智能上下文管理 🎯 v3.0

7. **任务级上下文确定** ⭐ 新增
   - Architect Agent 为每个任务确定精确的上下文需求
   - 使用 LLM 智能分析任务需要哪些 Blueprint 章节和依赖文件
   - **最小必要原则**：只提供真正需要的上下文，节省 token

8. **移除 Plan Lock** ⭐ 重大改进
   - 不再锁定任何文件，所有任务正常执行
   - 解决了"路由未注册"等问题
   - 依赖其他机制（ProjectContext + Schema 规范 + 一致性检查）保证质量

#### 解决的核心问题

这些机制解决了之前遇到的多个关键问题：
- ✅ **入口文件不一致** - `app/__init__.py` 和 `app/main.py` 结构统一
- ✅ **命名冲突** - 消除 `TaskCreate` vs `TaskCreateRequest` 这类问题
- ✅ **上下文缺失** - Agent 能看到前序 Agent 生成的完整代码
- ✅ **盲目猜测** - Agent 不再需要"猜测"依赖文件中的类名
- ✅ **Blueprint 是单一事实来源** - 所有架构和命名约定都来自 Blueprint

详见：
- **[架构改进文档](docs/ARCHITECTURE_IMPROVEMENTS.md)** - EntryPointAgent 和 Plan Lock
- **[ProjectContext 系统](docs/PROJECT_CONTEXT_SYSTEM.md)** - 上下文共享机制
- **[Schema 命名规范](docs/SCHEMA_NAMING_CONVENTIONS.md)** - 命名一致性保证
- **[移除 Plan Lock 升级](REMOVE_PLAN_LOCK_UPGRADE.md)** - 智能上下文管理 v3.0
- **[问题分析报告](ISSUE_ANALYSIS_MULTI_AGENT_CONTEXT.md)** - 真实案例分析

## License

MIT License

