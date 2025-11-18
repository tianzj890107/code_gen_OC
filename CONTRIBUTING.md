# 贡献指南

感谢您对 Multi-Agent 代码生成系统的兴趣！我们欢迎各种形式的贡献。

## 如何贡献

### 报告问题

如果您发现了 bug 或有功能建议，请创建一个 Issue：

1. 搜索现有 Issues，确保问题未被报告
2. 使用清晰的标题描述问题
3. 提供详细的问题描述：
   - 重现步骤
   - 预期行为
   - 实际行为
   - 环境信息（操作系统、Python 版本等）
   - 相关日志或截图

### 提交代码

1. **Fork 项目**
   ```bash
   # 点击 GitHub 页面上的 Fork 按钮
   ```

2. **克隆您的 Fork**
   ```bash
   git clone https://github.com/your-username/code_gen_spec.git
   cd code_gen_spec
   ```

3. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```

4. **设置开发环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -e .
   ```

5. **进行更改**
   - 编写代码
   - 添加测试
   - 确保代码符合项目规范

6. **运行测试和检查**
   ```bash
   # 运行测试
   pytest

   # 格式化代码
   black codegen/
   isort codegen/

   # 类型检查
   mypy codegen/
   ```

7. **提交更改**
   ```bash
   git add .
   git commit -m "描述您的更改"
   ```

8. **推送到 Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

9. **创建 Pull Request**
   - 访问 GitHub 上的原始仓库
   - 点击 "New Pull Request"
   - 选择您的分支
   - 填写 PR 描述

## 代码规范

### Python 代码风格

- 遵循 PEP 8
- 使用 Black 格式化（行长度 100）
- 使用 isort 整理导入
- 添加类型注解
- 编写文档字符串

### 提交信息规范

使用清晰的提交信息：

```
类型: 简短描述（不超过 50 个字符）

详细描述（如果需要）：
- 更改的内容
- 更改的原因
- 相关的 Issue 编号
```

类型：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式化
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具相关

### 测试要求

- 为新功能添加测试
- 确保所有测试通过
- 保持测试覆盖率

## 开发指南

### 项目结构

```
codegen/
├── agents/          # 各个 Agent 实现
├── models/          # 数据模型
├── orchestrator/    # 任务编排
├── utils/           # 工具函数
├── cli.py          # 命令行接口
└── config.py       # 配置管理
```

### 添加新 Agent

1. 在 `codegen/agents/` 创建新文件
2. 实现 Agent 类
3. 在 `__init__.py` 中导出
4. 添加测试
5. 更新文档

### 添加新功能

1. 创建 Issue 讨论功能
2. 获得反馈后开始实现
3. 添加测试和文档
4. 提交 Pull Request

## 获取帮助

- 查看 [README.md](README.md) 了解项目概览
- 阅读 [examples/quickstart.md](examples/quickstart.md) 了解使用方法
- 在 Issues 中提问

## 行为准则

- 尊重所有贡献者
- 保持友好和专业
- 接受建设性的批评
- 关注项目的最佳利益

感谢您的贡献！

