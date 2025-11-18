"""Integration Agent - 代码补丁应用和校验"""

import subprocess
from pathlib import Path
from typing import List

from codegen.models.blueprint import CodePatch, IntegrationResult
from codegen.agents.context import ContextAgent


class IntegrationAgent:
    """Integration Agent - 负责应用代码补丁并执行校验"""

    def __init__(self, context_agent: ContextAgent):
        """初始化 Integration Agent

        Args:
            context_agent: 上下文管理 Agent
        """
        self.context_agent = context_agent
        self.project_root = context_agent.project_root

    def apply_patch(self, patch: CodePatch) -> IntegrationResult:
        """应用代码补丁

        Args:
            patch: 代码补丁对象

        Returns:
            集成结果对象
        """
        result = IntegrationResult(
            task_id=patch.task_id,
            success=False,
            updated_files=[],
            lint_passed=True,
            tests_passed=True,
            errors=[],
        )

        try:
            # 应用补丁
            if patch.operation in ["create", "update"]:
                self._apply_content_patch(patch)
                result.updated_files.append(patch.file_path)
            elif patch.operation == "delete":
                self._delete_file(patch.file_path)
                result.updated_files.append(patch.file_path)

            # 格式化代码
            format_success = self._format_code(patch.file_path)
            if not format_success:
                result.errors.append(f"代码格式化失败: {patch.file_path}")

            # 运行代码检查
            lint_result = self._run_lint(patch.file_path)
            result.lint_passed = lint_result["success"]
            if not lint_result["success"]:
                result.errors.extend(lint_result["errors"])

            # 刷新上下文索引
            self.context_agent.refresh_index()

            # 如果没有错误，标记为成功
            if not result.errors:
                result.success = True

        except Exception as e:
            result.errors.append(f"应用补丁失败: {str(e)}")

        return result

    def _apply_content_patch(self, patch: CodePatch) -> None:
        """应用内容补丁

        Args:
            patch: 代码补丁对象
        """
        file_path = self.project_root / patch.file_path

        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入内容
        if patch.patch_type == "full_content" and patch.new_content is not None:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(patch.new_content)
        elif patch.patch_type == "unified_diff" and patch.patch is not None:
            # 这里简化处理，实际应该使用 patch 命令或库
            # 暂时不支持 unified_diff
            raise NotImplementedError("unified_diff 暂未实现")
        else:
            raise ValueError(f"无效的补丁类型: {patch.patch_type}")

    def _delete_file(self, file_path: str) -> None:
        """删除文件

        Args:
            file_path: 文件路径
        """
        full_path = self.project_root / file_path
        if full_path.exists():
            full_path.unlink()

    def _format_code(self, file_path: str) -> bool:
        """格式化代码

        Args:
            file_path: 文件路径

        Returns:
            是否成功
        """
        full_path = self.project_root / file_path

        # 根据文件类型选择格式化工具
        if file_path.endswith(".py"):
            return self._format_python(full_path)
        elif file_path.endswith((".js", ".ts", ".jsx", ".tsx")):
            return self._format_javascript(full_path)
        else:
            # 其他类型暂不格式化
            return True

    def _format_python(self, file_path: Path) -> bool:
        """格式化 Python 代码

        Args:
            file_path: 文件路径

        Returns:
            是否成功
        """
        try:
            # 使用 black 格式化
            subprocess.run(
                ["black", str(file_path), "--quiet"],
                cwd=self.project_root,
                capture_output=True,
                timeout=30,
            )

            # 使用 isort 整理导入
            subprocess.run(
                ["isort", str(file_path), "--quiet"],
                cwd=self.project_root,
                capture_output=True,
                timeout=30,
            )

            return True
        except subprocess.TimeoutExpired:
            print(f"格式化超时: {file_path}")
            return False
        except FileNotFoundError:
            # 工具未安装，跳过格式化
            return True
        except Exception as e:
            print(f"格式化失败: {file_path}, 错误: {e}")
            return False

    def _format_javascript(self, file_path: Path) -> bool:
        """格式化 JavaScript/TypeScript 代码

        Args:
            file_path: 文件路径

        Returns:
            是否成功
        """
        try:
            # 使用 prettier 格式化
            subprocess.run(
                ["npx", "prettier", "--write", str(file_path)],
                cwd=self.project_root,
                capture_output=True,
                timeout=30,
            )
            return True
        except subprocess.TimeoutExpired:
            print(f"格式化超时: {file_path}")
            return False
        except FileNotFoundError:
            # 工具未安装，跳过格式化
            return True
        except Exception as e:
            print(f"格式化失败: {file_path}, 错误: {e}")
            return False

    def _run_lint(self, file_path: str) -> dict:
        """运行代码检查

        Args:
            file_path: 文件路径

        Returns:
            检查结果字典
        """
        result = {"success": True, "errors": []}

        full_path = self.project_root / file_path

        # 根据文件类型选择检查工具
        if file_path.endswith(".py"):
            lint_result = self._lint_python(full_path)
            result["success"] = lint_result["success"]
            result["errors"].extend(lint_result["errors"])

        return result

    def _lint_python(self, file_path: Path) -> dict:
        """检查 Python 代码

        Args:
            file_path: 文件路径

        Returns:
            检查结果字典
        """
        result = {"success": True, "errors": []}

        try:
            # 使用 mypy 进行类型检查（宽松模式）
            proc = subprocess.run(
                ["mypy", str(file_path), "--ignore-missing-imports", "--no-error-summary"],
                cwd=self.project_root,
                capture_output=True,
                timeout=30,
                text=True,
            )

            if proc.returncode != 0 and proc.stdout:
                # mypy 有错误，但我们不强制要求通过
                # 只记录警告
                result["errors"].append(f"类型检查警告:\n{proc.stdout}")

        except FileNotFoundError:
            # mypy 未安装，跳过检查
            pass
        except Exception as e:
            result["errors"].append(f"类型检查失败: {str(e)}")

        return result

    def run_tests(self, file_path: str) -> dict:
        """运行测试

        Args:
            file_path: 文件路径

        Returns:
            测试结果字典
        """
        result = {"success": True, "errors": []}

        # 根据项目类型运行测试
        if self.context_agent.blueprint.conventions.test_framework == "pytest":
            test_result = self._run_pytest(file_path)
            result["success"] = test_result["success"]
            result["errors"].extend(test_result["errors"])

        return result

    def _run_pytest(self, file_path: str) -> dict:
        """运行 pytest

        Args:
            file_path: 文件路径

        Returns:
            测试结果字典
        """
        result = {"success": True, "errors": []}

        try:
            # 查找对应的测试文件
            test_file = self._find_test_file(file_path)
            if not test_file:
                # 没有测试文件，跳过
                return result

            proc = subprocess.run(
                ["pytest", str(test_file), "-v"],
                cwd=self.project_root,
                capture_output=True,
                timeout=60,
                text=True,
            )

            if proc.returncode != 0:
                result["success"] = False
                result["errors"].append(f"测试失败:\n{proc.stdout}")

        except FileNotFoundError:
            # pytest 未安装，跳过测试
            pass
        except subprocess.TimeoutExpired:
            result["success"] = False
            result["errors"].append("测试超时")
        except Exception as e:
            result["success"] = False
            result["errors"].append(f"运行测试失败: {str(e)}")

        return result

    def _find_test_file(self, file_path: str) -> Path | None:
        """查找对应的测试文件

        Args:
            file_path: 源文件路径

        Returns:
            测试文件路径，如果不存在则返回 None
        """
        # 简单实现：在 tests/ 目录下查找对应的 test_*.py 文件
        file_name = Path(file_path).stem
        test_file = self.project_root / "tests" / f"test_{file_name}.py"

        if test_file.exists():
            return test_file

        return None

