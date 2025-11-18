# 更新日志

本项目的所有重要变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
并且本项目遵守 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### 已添加
- 初始版本发布
- Doc2Blueprint Agent：Markdown 文档转 Blueprint JSON
- Multi-Agent 代码生成系统：
  - Architect Agent：任务规划
  - CodeGen Agent：代码生成
  - Integration Agent：补丁应用和校验
  - Context Agent：上下文管理
  - Task Orchestrator：任务调度
- CLI 工具：
  - `doc2blueprint`: 文档转 Blueprint
  - `generate`: 基于 Blueprint 生成代码
  - `run`: 一键执行完整流程
  - `info`: 查看 Blueprint 信息
- 支持 OpenAI 和 Anthropic LLM
- 代码格式化和检查集成（black, isort, mypy）
- 示例项目方案文档
- 完整的项目文档和快速开始指南

### 计划添加
- 更多编程语言和框架支持
- 增量更新现有项目的能力
- 更智能的依赖分析
- 更完善的测试生成
- Web UI 界面
- 项目模板系统
- 多文件上下文分析优化

## [0.1.0] - 2024-11-17

### 已添加
- 项目初始化
- 基础架构实现
- 核心功能开发

