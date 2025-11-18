#!/bin/bash
# Linux/Mac shell 脚本 - 运行示例项目

echo "Multi-Agent 代码生成系统 - 运行示例"
echo "====================================="
echo ""

# 检查虚拟环境
if [ ! -f "venv/bin/activate" ]; then
    echo "错误: 未找到虚拟环境，请先运行以下命令创建虚拟环境："
    echo "  python -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "警告: 未找到 .env 文件"
    echo "请从 .env.example 复制并配置 API 密钥："
    echo "  cp .env.example .env"
    echo ""
    read -p "按任意键继续..."
    exit 1
fi

# 运行示例
echo "开始运行示例项目..."
echo ""
python -m codegen.cli run examples/project_plan.md -t ./workspace

echo ""
echo "完成！生成的代码位于 workspace/ 目录"

