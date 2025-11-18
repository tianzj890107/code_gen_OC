"""LLM 调用日志记录器"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


class LLMLogger:
    """记录 LLM 调用的输入输出和执行结果"""

    def __init__(self, log_dir: Optional[Path] = None, enabled: bool = True):
        """初始化日志记录器

        Args:
            log_dir: 日志目录，如果为 None 则使用当前目录下的 logs
            enabled: 是否启用日志记录
        """
        self.enabled = enabled
        if not enabled:
            return

        if log_dir is None:
            log_dir = Path.cwd() / "logs"

        self.log_dir = log_dir
        self.log_dir.mkdir(exist_ok=True, parents=True)

        # 创建当前会话的日志文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_id = timestamp
        self.log_file = self.log_dir / f"llm_session_{timestamp}.jsonl"
        self.text_log_file = self.log_dir / f"llm_session_{timestamp}.txt"

        # 初始化日志文件
        self._write_header()

    def _write_header(self):
        """写入日志文件头部"""
        if not self.enabled:
            return

        header = {
            "session_id": self.session_id,
            "start_time": datetime.now().isoformat(),
            "type": "session_start",
        }

        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write(json.dumps(header, ensure_ascii=False) + "\n")

        with open(self.text_log_file, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write(f"LLM 调用日志 - 会话 {self.session_id}\n")
            f.write(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

    def log_llm_call(
        self,
        agent_name: str,
        provider: str,
        model: str,
        system_prompt: str,
        user_message: str,
        response: str,
        temperature: float,
        max_tokens: int,
        duration: float,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """记录 LLM 调用

        Args:
            agent_name: Agent 名称
            provider: LLM 提供商
            model: 模型名称
            system_prompt: 系统提示
            user_message: 用户消息
            response: LLM 响应
            temperature: 温度参数
            max_tokens: 最大 token 数
            duration: 调用耗时（秒）
            error: 错误信息（如果有）
            metadata: 额外的元数据
        """
        if not self.enabled:
            return

        timestamp = datetime.now().isoformat()

        # JSON 格式日志
        log_entry = {
            "type": "llm_call",
            "timestamp": timestamp,
            "agent": agent_name,
            "provider": provider,
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "duration": duration,
            "system_prompt": system_prompt,
            "user_message": user_message,
            "response": response,
            "error": error,
            "metadata": metadata or {},
        }

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 文本格式日志（更易读）
        with open(self.text_log_file, "a", encoding="utf-8") as f:
            f.write("-" * 80 + "\n")
            f.write(f"[{timestamp}] {agent_name} - {provider}/{model}\n")
            f.write("-" * 80 + "\n")
            f.write(f"温度: {temperature} | 最大Tokens: {max_tokens} | 耗时: {duration:.2f}s\n")
            f.write("\n")

            f.write("【系统提示】\n")
            f.write(system_prompt + "\n\n")

            f.write("【用户消息】\n")
            f.write(user_message + "\n\n")

            if error:
                f.write("【错误】\n")
                f.write(error + "\n\n")
            else:
                f.write("【LLM 响应】\n")
                f.write(response + "\n\n")

            if metadata:
                f.write("【元数据】\n")
                f.write(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n\n")

            f.write("\n")

    def log_agent_execution(
        self,
        agent_name: str,
        action: str,
        input_data: Any,
        output_data: Any,
        success: bool,
        duration: float,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """记录 Agent 执行结果

        Args:
            agent_name: Agent 名称
            action: 执行的操作
            input_data: 输入数据
            output_data: 输出数据
            success: 是否成功
            duration: 执行耗时（秒）
            error: 错误信息（如果有）
            metadata: 额外的元数据
        """
        if not self.enabled:
            return

        timestamp = datetime.now().isoformat()

        # JSON 格式日志
        log_entry = {
            "type": "agent_execution",
            "timestamp": timestamp,
            "agent": agent_name,
            "action": action,
            "input": str(input_data)[:1000],  # 限制长度
            "output": str(output_data)[:1000],  # 限制长度
            "success": success,
            "duration": duration,
            "error": error,
            "metadata": metadata or {},
        }

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 文本格式日志
        with open(self.text_log_file, "a", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write(f"[{timestamp}] Agent 执行: {agent_name} - {action}\n")
            f.write("=" * 80 + "\n")
            f.write(f"状态: {'✓ 成功' if success else '✗ 失败'} | 耗时: {duration:.2f}s\n")
            f.write("\n")

            if error:
                f.write("【错误】\n")
                f.write(error + "\n\n")

            if metadata:
                f.write("【元数据】\n")
                f.write(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n\n")

            f.write("\n")

    def log_task_execution(
        self,
        task_id: str,
        task_name: str,
        dependencies: list,
        result: str,
        files_generated: list,
        success: bool,
        duration: float,
        error: Optional[str] = None,
    ):
        """记录任务执行结果

        Args:
            task_id: 任务 ID
            task_name: 任务名称
            dependencies: 依赖任务
            result: 执行结果
            files_generated: 生成的文件列表
            success: 是否成功
            duration: 执行耗时（秒）
            error: 错误信息（如果有）
        """
        if not self.enabled:
            return

        timestamp = datetime.now().isoformat()

        # JSON 格式日志
        log_entry = {
            "type": "task_execution",
            "timestamp": timestamp,
            "task_id": task_id,
            "task_name": task_name,
            "dependencies": dependencies,
            "result": result,
            "files_generated": files_generated,
            "success": success,
            "duration": duration,
            "error": error,
        }

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 文本格式日志
        with open(self.text_log_file, "a", encoding="utf-8") as f:
            f.write("+" * 80 + "\n")
            f.write(f"[{timestamp}] 任务: {task_name} ({task_id})\n")
            f.write("+" * 80 + "\n")
            f.write(f"状态: {'✓ 成功' if success else '✗ 失败'} | 耗时: {duration:.2f}s\n")

            if dependencies:
                f.write(f"依赖: {', '.join(dependencies)}\n")

            if files_generated:
                f.write(f"生成文件: {', '.join(files_generated)}\n")

            f.write("\n")

            if error:
                f.write("【错误】\n")
                f.write(error + "\n\n")

            f.write("\n")

    def log_session_summary(self, summary: Dict[str, Any]):
        """记录会话摘要

        Args:
            summary: 会话摘要信息
        """
        if not self.enabled:
            return

        timestamp = datetime.now().isoformat()

        # JSON 格式日志
        log_entry = {
            "type": "session_summary",
            "timestamp": timestamp,
            "summary": summary,
        }

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 文本格式日志
        with open(self.text_log_file, "a", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write("会话摘要\n")
            f.write("=" * 80 + "\n")
            f.write(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("\n")
            f.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
            f.write("\n")
            f.write("=" * 80 + "\n")

    def get_log_files(self) -> Dict[str, Path]:
        """获取日志文件路径"""
        if not self.enabled:
            return {}

        return {
            "json_log": self.log_file,
            "text_log": self.text_log_file,
        }


# 全局日志记录器实例
_global_logger: Optional[LLMLogger] = None


def get_logger() -> Optional[LLMLogger]:
    """获取全局日志记录器"""
    return _global_logger


def init_logger(log_dir: Optional[Path] = None, enabled: bool = True) -> LLMLogger:
    """初始化全局日志记录器

    Args:
        log_dir: 日志目录
        enabled: 是否启用日志记录

    Returns:
        日志记录器实例
    """
    global _global_logger
    _global_logger = LLMLogger(log_dir=log_dir, enabled=enabled)
    return _global_logger


def close_logger():
    """关闭全局日志记录器"""
    global _global_logger
    _global_logger = None

