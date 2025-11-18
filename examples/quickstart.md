# 快速开始指南

本指南将帮助您快速上手 Multi-Agent 代码生成系统。

## 前置要求

- Python 3.9 或更高版本
- pip 包管理器
- OpenAI API Key 或 Anthropic API Key

## 安装步骤

### 1. 克隆或下载项目

```bash
# 如果使用 git
git clone <repository_url>
cd code_gen_spec

# 或者直接解压下载的压缩包
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt

# 或者使用 setup.py 安装
pip install -e .
```

### 4. 配置环境变量

创建 `.env` 文件（可以从 `.env.example` 复制）：

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

编辑 `.env` 文件，填入您的 API 密钥：

```env
# 选择 LLM 提供商（openai 或 anthropic）
LLM_PROVIDER=openai

# 填入对应的 API Key
OPENAI_API_KEY=sk-your-key-here
# 或
ANTHROPIC_API_KEY=your-key-here
```

## 使用示例

### 方式一：一键执行（推荐）

从项目方案文档直接生成代码：

```bash
python -m codegen.cli run examples/project_plan.md -t ./workspace
```

这个命令会：
1. 解析 `project_plan.md` 生成 Blueprint
2. 基于 Blueprint 规划任务
3. 自动生成代码到 `./workspace` 目录

### 方式二：分步执行

#### 步骤 1：生成 Blueprint

```bash
python -m codegen.cli doc2blueprint examples/project_plan.md -o output/blueprint.json
```

#### 步骤 2：基于 Blueprint 生成代码

```bash
python -m codegen.cli generate output/blueprint.json -t ./workspace
```

#### 步骤 3：查看 Blueprint 信息

```bash
python -m codegen.cli info output/blueprint.json
```

## 创建自己的项目

### 1. 编写项目方案文档

参考 `examples/project_plan.md`，创建您自己的项目方案文档。文档应包含：

- **项目背景与目标**：说明项目的目的
- **业务域与模块划分**：列出项目包含的模块
- **核心用例**：描述主要的使用场景
- **API 设计**：详细定义每个 API 接口
  - 名称、描述
  - HTTP 方法和路径
  - 请求和响应字段
- **数据实体**：定义数据模型
  - 实体名称
  - 字段列表（名称、类型、描述）
- **技术栈与约束**：指定使用的技术
  - 编程语言
  - 框架
  - 数据库
  - 测试框架等

### 2. 运行代码生成

```bash
python -m codegen.cli run your_project_plan.md -t ./your_project
```

### 3. 检查生成的代码

生成的代码将位于指定的目标目录（如 `./your_project`）中。

### 4. 运行和测试

进入项目目录，安装依赖并运行：

```bash
cd your_project

# 安装项目依赖（如果有 requirements.txt）
pip install -r requirements.txt

# 运行项目（具体命令取决于生成的项目类型）
# 例如 FastAPI 项目：
uvicorn main:app --reload
```

## 常见问题

### 1. API Key 无效

确保您的 `.env` 文件中的 API Key 正确无误，并且有足够的配额。

### 2. 生成的代码不完整

- 检查项目方案文档是否足够详细
- 尝试增加 API 定义中的详细信息
- 查看 Blueprint JSON 是否正确生成

### 3. 依赖包安装失败

- 确保使用 Python 3.9+
- 尝试升级 pip：`pip install --upgrade pip`
- 使用国内镜像：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

### 4. 代码格式化工具未安装

系统会尝试使用 `black` 和 `isort` 格式化 Python 代码。如果未安装，会跳过格式化步骤。

安装格式化工具：

```bash
pip install black isort mypy
```

## 高级用法

### 自定义 LLM 模型

在 `.env` 文件中指定模型：

```env
OPENAI_MODEL=gpt-4-turbo-preview
# 或
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

### 修改输出路径

```bash
# 自定义 Blueprint 输出路径
python -m codegen.cli doc2blueprint examples/project_plan.md -o custom/path/blueprint.json

# 自定义代码生成目录
python -m codegen.cli generate output/blueprint.json -t custom/project/path
```

## 下一步

- 阅读 [README.md](../README.md) 了解系统架构
- 查看 [project_plan.md](project_plan.md) 了解文档格式
- 尝试修改示例项目，生成自己的代码

## 获取帮助

查看命令帮助：

```bash
python -m codegen.cli --help
python -m codegen.cli run --help
python -m codegen.cli doc2blueprint --help
python -m codegen.cli generate --help
```

