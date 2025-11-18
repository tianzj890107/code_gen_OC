# 合同风险分析服务（Contract Risk Analysis Service）

## 1. 项目背景与目标

- **背景**：用于对合同进行担保条款分析、违约风险评估
- **目标**：提供标准化 API 给合同录入系统调用，实现自动化的合同风险分析

## 2. 业务域与模块划分

### 模块列表

- **模块1**：合同解析模块（contract_parsing）
  - 负责合同文本的解析和预处理

- **模块2**：担保分析模块（guarantee_analysis）
  - 识别和分析合同中的担保条款

- **模块3**：风险评分模块（risk_scoring）
  - 对合同进行风险评分和等级评定

## 3. 核心用例

- **UC01**：上传合同文本 → 返回担保条款识别结果
- **UC02**：合同整体风险评分及等级评定
- **UC03**：查询历史合同的风险分析结果

## 4. API 设计

### 4.1 担保条款分析接口

- **名称**：分析合同担保条款
- **模块**：guarantee_analysis
- **方法**：POST
- **路径**：/contracts/analyze
- **请求字段**：
  - contract_id: string（合同ID）
  - content: string（合同全文）
- **响应字段**：
  - clauses: list（担保条款列表）
  - summary: string（分析摘要）

### 4.2 风险评分接口

- **名称**：查询合同风险评分
- **模块**：risk_scoring
- **方法**：GET
- **路径**：/contracts/{contract_id}/risk-score
- **响应字段**：
  - score: float（风险分数，0-100）
  - level: string（风险等级：HIGH/MEDIUM/LOW）
  - factors: list（风险因素列表）

### 4.3 合同提交接口

- **名称**：提交合同进行分析
- **模块**：contract_parsing
- **方法**：POST
- **路径**：/contracts
- **请求字段**：
  - title: string（合同标题）
  - content: string（合同内容）
  - signed_at: string（签署日期，ISO 8601 格式）
- **响应字段**：
  - id: string（合同ID）
  - status: string（处理状态）

## 5. 核心数据实体

### Contract（合同）

- **id**: string（合同ID）
- **title**: string（合同标题）
- **content**: string（合同内容）
- **signed_at**: datetime（签署时间）
- **status**: string（处理状态）

### GuaranteeClause（担保条款）

- **id**: string（条款ID）
- **contract_id**: string（关联的合同ID）
- **clause_type**: string（条款类型）
- **content**: string（条款内容）
- **risk_level**: string（风险等级）

### RiskScore（风险评分）

- **contract_id**: string（合同ID）
- **score**: float（风险分数）
- **level**: string（风险等级）
- **factors**: list（风险因素）
- **created_at**: datetime（评估时间）

## 6. 技术栈与约束

- **语言**：Python 3.9+
- **框架**：FastAPI
- **数据库**：PostgreSQL
- **ORM**：SQLAlchemy
- **日志**：结构化 JSON 日志
- **错误码**：统一 {code, message, data} 包装
- **测试**：pytest
- **文档**：自动生成 OpenAPI 文档

## 7. 技术规范

### 7.1 API 规范

- RESTful 风格
- 统一的错误响应格式
- 所有时间使用 ISO 8601 格式
- 支持分页查询

### 7.2 代码规范

- 使用类型注解（Type Hints）
- 遵循 PEP 8 代码风格
- 所有公共函数必须有文档字符串
- 单元测试覆盖率不低于 80%

### 7.3 错误处理

- 使用标准的 HTTP 状态码
- 错误响应包含详细的错误信息和错误码
- 记录所有错误到日志系统

