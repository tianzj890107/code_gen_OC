.PHONY: help install test format lint clean example

help:
	@echo "Multi-Agent 代码生成系统 - 可用命令："
	@echo ""
	@echo "  make install    - 安装项目依赖"
	@echo "  make test       - 运行测试"
	@echo "  make format     - 格式化代码"
	@echo "  make lint       - 运行代码检查"
	@echo "  make clean      - 清理临时文件"
	@echo "  make example    - 运行示例项目"
	@echo ""

install:
	pip install -r requirements.txt
	pip install -e .

test:
	pytest tests/ -v

format:
	black codegen/
	isort codegen/

lint:
	mypy codegen/
	black --check codegen/
	isort --check codegen/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf build/ dist/

example:
	python -m codegen.cli run examples/project_plan.md -t ./workspace

