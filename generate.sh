#!/bin/bash
# Linux/Mac 快速生成脚本
# 用法: ./generate.sh <项目方案.md> [目标目录]

echo "========================================"
echo "Multi-Agent 代码生成系统"
echo "========================================"
echo ""

# 检查参数
if [ $# -eq 0 ]; then
    echo "错误: 请提供项目方案文档路径"
    echo ""
    echo "用法: ./generate.sh <项目方案.md> [目标目录]"
    echo ""
    echo "示例:"
    echo "  ./generate.sh my_project.md"
    echo "  ./generate.sh examples/project_plan.md ./my_project"
    echo ""
    exit 1
fi

# 检查文件是否存在
if [ ! -f "$1" ]; then
    echo "错误: 文件不存在: $1"
    echo ""
    exit 1
fi

# 确定目标目录
TARGET_DIR="${2:-./workspace}"

echo "项目方案文档: $1"
echo "目标目录: $TARGET_DIR"
echo ""

# 检查并激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
fi

# 检查配置
if [ ! -f ".env" ]; then
    echo "警告: 未找到 .env 配置文件"
    echo "请先运行配置向导: python setup_config.py"
    echo ""
    exit 1
fi

# 执行生成
echo "开始生成代码..."
echo ""
python -m codegen.cli run "$1" -t "$TARGET_DIR"

# 检查结果
if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "代码生成完成！"
    echo "========================================"
    echo ""
    echo "生成的代码位于: $TARGET_DIR"
    echo ""
    echo "下一步:"
    echo "  1. 进入目录: cd $TARGET_DIR"
    echo "  2. 查看代码: ls -la"
    echo "  3. 安装依赖: pip install -r requirements.txt"
    echo "  4. 运行项目: python main.py 或 uvicorn main:app --reload"
    echo ""
else
    echo ""
    echo "========================================"
    echo "生成失败，请查看错误信息"
    echo "========================================"
    echo ""
fi

