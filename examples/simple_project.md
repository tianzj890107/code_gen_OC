# 简单待办事项 API

一个最简单的待办事项管理 API 示例。

## 1. 项目背景与目标

- **背景**：创建一个简单的待办事项管理系统
- **目标**：提供基本的增删改查功能

## 2. 业务域与模块划分

- **模块1**：任务管理模块（task_management）
  - 负责待办任务的管理

## 3. 核心用例

- **UC01**：创建新任务
- **UC02**：查看任务列表
- **UC03**：更新任务状态
- **UC04**：删除任务

## 4. API 设计

### 4.1 创建任务接口

- **名称**：创建任务
- **模块**：task_management
- **方法**：POST
- **路径**：/tasks
- **请求字段**：
  - title: string（任务标题）
  - description: string（任务描述，可选）
- **响应字段**：
  - id: string（任务ID）
  - title: string（任务标题）
  - description: string（任务描述）
  - status: string（任务状态）
  - created_at: string（创建时间）

### 4.2 获取任务列表接口

- **名称**：获取任务列表
- **模块**：task_management
- **方法**：GET
- **路径**：/tasks
- **响应字段**：
  - tasks: list（任务列表）
  - total: integer（总数）

### 4.3 更新任务接口

- **名称**：更新任务
- **模块**：task_management
- **方法**：PUT
- **路径**：/tasks/{task_id}
- **请求字段**：
  - title: string（任务标题，可选）
  - description: string（任务描述，可选）
  - status: string（任务状态，可选）
- **响应字段**：
  - id: string（任务ID）
  - title: string（任务标题）
  - status: string（任务状态）

### 4.4 删除任务接口

- **名称**：删除任务
- **模块**：task_management
- **方法**：DELETE
- **路径**：/tasks/{task_id}
- **响应字段**：
  - success: boolean（是否成功）
  - message: string（消息）

## 5. 核心数据实体

### Task（任务）

- **id**: string（任务ID）
- **title**: string（任务标题）
- **description**: string（任务描述）
- **status**: string（任务状态：pending/completed）
- **created_at**: datetime（创建时间）
- **updated_at**: datetime（更新时间）

## 6. 技术栈与约束

- **语言**：Python 3.9+
- **框架**：FastAPI
- **数据库**：SQLite（简单起见）
- **日志**：结构化 JSON 日志
- **错误码**：统一 {code, message, data} 包装
- **测试**：pytest

## 7. 技术规范

### 7.1 API 规范

- RESTful 风格
- 统一的错误响应格式
- 所有时间使用 ISO 8601 格式

### 7.2 代码规范

- 使用类型注解（Type Hints）
- 遵循 PEP 8 代码风格
- 所有公共函数必须有文档字符串

