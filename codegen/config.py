"""配置管理模块"""

import os
from pathlib import Path
from typing import Dict, Literal, Optional

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class AgentLLMConfig:
    """单个Agent的LLM配置"""

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def get_effective_config(self, default_config: "Config") -> Dict[str, any]:
        """获取有效配置（优先使用自定义配置，否则使用默认配置）"""
        provider = self.provider or default_config.LLM_PROVIDER

        if provider == "openai":
            model = self.model or default_config.OPENAI_MODEL
        else:
            model = self.model or default_config.ANTHROPIC_MODEL

        return {
            "provider": provider,
            "model": model,
            "temperature": self.temperature
            if self.temperature is not None
            else default_config.DEFAULT_TEMPERATURE,
            "max_tokens": self.max_tokens
            if self.max_tokens is not None
            else default_config.DEFAULT_MAX_TOKENS,
        }


class Config:
    """全局配置类"""

    # ========== 基础 LLM 配置 ==========
    LLM_PROVIDER: Literal["openai", "anthropic"] = os.getenv("LLM_PROVIDER", "openai")  # type: ignore
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")

    # ========== 默认 LLM 参数 ==========
    DEFAULT_TEMPERATURE: float = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
    DEFAULT_MAX_TOKENS: int = int(os.getenv("DEFAULT_MAX_TOKENS", "4000"))

    # ========== 日志配置 ==========
    ENABLE_LLM_LOGGING: bool = os.getenv("ENABLE_LLM_LOGGING", "true").lower() == "true"
    LOG_DIR: str = os.getenv("LOG_DIR", "logs")

    # ========== 各 Agent 专属配置 ==========
    # Doc2Blueprint Agent 配置
    DOC2BLUEPRINT_PROVIDER: Optional[str] = os.getenv("DOC2BLUEPRINT_PROVIDER")
    DOC2BLUEPRINT_MODEL: Optional[str] = os.getenv("DOC2BLUEPRINT_MODEL")
    DOC2BLUEPRINT_TEMPERATURE: Optional[float] = (
        float(os.getenv("DOC2BLUEPRINT_TEMPERATURE"))
        if os.getenv("DOC2BLUEPRINT_TEMPERATURE")
        else None
    )
    DOC2BLUEPRINT_MAX_TOKENS: Optional[int] = (
        int(os.getenv("DOC2BLUEPRINT_MAX_TOKENS"))
        if os.getenv("DOC2BLUEPRINT_MAX_TOKENS")
        else None
    )

    # Architect Agent 配置
    ARCHITECT_PROVIDER: Optional[str] = os.getenv("ARCHITECT_PROVIDER")
    ARCHITECT_MODEL: Optional[str] = os.getenv("ARCHITECT_MODEL")
    ARCHITECT_TEMPERATURE: Optional[float] = (
        float(os.getenv("ARCHITECT_TEMPERATURE")) if os.getenv("ARCHITECT_TEMPERATURE") else None
    )
    ARCHITECT_MAX_TOKENS: Optional[int] = (
        int(os.getenv("ARCHITECT_MAX_TOKENS")) if os.getenv("ARCHITECT_MAX_TOKENS") else None
    )

    # CodeGen Agent 配置
    CODEGEN_PROVIDER: Optional[str] = os.getenv("CODEGEN_PROVIDER")
    CODEGEN_MODEL: Optional[str] = os.getenv("CODEGEN_MODEL")
    CODEGEN_TEMPERATURE: Optional[float] = (
        float(os.getenv("CODEGEN_TEMPERATURE")) if os.getenv("CODEGEN_TEMPERATURE") else None
    )
    CODEGEN_MAX_TOKENS: Optional[int] = (
        int(os.getenv("CODEGEN_MAX_TOKENS")) if os.getenv("CODEGEN_MAX_TOKENS") else None
    )

    # ========== 项目配置 ==========
    PROJECT_ROOT: Path = Path(os.getenv("PROJECT_ROOT", "./workspace"))
    BLUEPRINT_OUTPUT: Path = Path(os.getenv("BLUEPRINT_OUTPUT", "./output/blueprint.json"))

    # 确保输出目录存在
    @classmethod
    def ensure_output_dirs(cls) -> None:
        """确保输出目录存在"""
        cls.BLUEPRINT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        cls.PROJECT_ROOT.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_agent_config(cls, agent_name: str) -> AgentLLMConfig:
        """获取指定Agent的配置

        Args:
            agent_name: Agent名称 ('doc2blueprint', 'architect', 'codegen')

        Returns:
            AgentLLMConfig对象
        """
        agent_name = agent_name.upper()

        return AgentLLMConfig(
            provider=getattr(cls, f"{agent_name}_PROVIDER", None),
            model=getattr(cls, f"{agent_name}_MODEL", None),
            temperature=getattr(cls, f"{agent_name}_TEMPERATURE", None),
            max_tokens=getattr(cls, f"{agent_name}_MAX_TOKENS", None),
        )


config = Config()

