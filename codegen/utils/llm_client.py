"""LLM 客户端封装"""

import json
import time
from typing import Any, Dict, List, Literal, Optional

from codegen.config import AgentLLMConfig, config
from codegen.utils.llm_logger import get_logger


class LLMClient:
    """LLM 客户端，支持 OpenAI 和 Anthropic"""

    def __init__(
        self,
        provider: Optional[Literal["openai", "anthropic"]] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        agent_name: str = "Unknown",
    ):
        """初始化 LLM 客户端

        Args:
            provider: LLM 提供商，默认使用配置中的值
            model: 模型名称，默认使用配置中的值
            temperature: 默认温度，默认使用配置中的值
            max_tokens: 默认最大token数，默认使用配置中的值
            agent_name: Agent 名称（用于日志记录）
        """
        self.provider = provider or config.LLM_PROVIDER
        self.model = model
        self.default_temperature = temperature or config.DEFAULT_TEMPERATURE
        self.default_max_tokens = max_tokens or config.DEFAULT_MAX_TOKENS
        self.agent_name = agent_name

        if self.provider == "openai":
            try:
                from openai import OpenAI

                self.client = OpenAI(api_key=config.OPENAI_API_KEY)
                self.model = self.model or config.OPENAI_MODEL
            except ImportError:
                raise ImportError("请安装 openai 包: pip install openai")
        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic

                self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
                self.model = self.model or config.ANTHROPIC_MODEL
            except ImportError:
                raise ImportError("请安装 anthropic 包: pip install anthropic")
        else:
            raise ValueError(f"不支持的 LLM 提供商: {self.provider}")

    @classmethod
    def from_agent_config(cls, agent_name: str) -> "LLMClient":
        """从Agent配置创建LLM客户端

        Args:
            agent_name: Agent名称 ('doc2blueprint', 'architect', 'codegen')

        Returns:
            LLMClient实例
        """
        agent_config = config.get_agent_config(agent_name)
        effective_config = agent_config.get_effective_config(config)

        return cls(
            provider=effective_config["provider"],
            model=effective_config["model"],
            temperature=effective_config["temperature"],
            max_tokens=effective_config["max_tokens"],
            agent_name=agent_name.replace("_", " ").title(),
        )

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """发送聊天请求

        Args:
            system_prompt: 系统提示
            user_message: 用户消息
            temperature: 温度参数，默认使用实例的default_temperature
            max_tokens: 最大token数，默认使用实例的default_max_tokens

        Returns:
            LLM 的响应文本
        """
        # 使用默认值
        temp = temperature if temperature is not None else self.default_temperature
        tokens = max_tokens if max_tokens is not None else self.default_max_tokens

        # 记录开始时间
        start_time = time.time()
        error = None
        response = ""

        try:
            if self.provider == "openai":
                response = self._chat_openai(system_prompt, user_message, temp, tokens)
            else:
                response = self._chat_anthropic(system_prompt, user_message, temp, tokens)
            return response
        except Exception as e:
            error = str(e)
            raise
        finally:
            # 记录调用日志
            duration = time.time() - start_time
            logger = get_logger()
            if logger:
                logger.log_llm_call(
                    agent_name=self.agent_name,
                    provider=self.provider,
                    model=self.model,
                    system_prompt=system_prompt,
                    user_message=user_message,
                    response=response,
                    temperature=temp,
                    max_tokens=tokens,
                    duration=duration,
                    error=error,
                )

    def _chat_openai(
        self, system_prompt: str, user_message: str, temperature: float, max_tokens: int
    ) -> str:
        """调用 OpenAI API"""
        # 构建基本参数
        params = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature,
        }
        
        # 根据模型版本选择正确的 token 参数
        # 策略：只有明确的旧模型才使用 max_tokens，其他都使用 max_completion_tokens
        # 旧模型列表（使用 max_tokens）
        old_models = [
            'gpt-4-turbo-preview',
            'gpt-4-turbo-2024-04-09',
            'gpt-4-0125-preview',
            'gpt-4-1106-preview',
            'gpt-4-0613',
            'gpt-4-32k',
            'gpt-3.5-turbo',
        ]
        
        # 检查是否是旧模型
        use_max_tokens = False
        model_lower = self.model.lower()
        
        # 精确匹配旧模型
        if any(old_model in model_lower for old_model in old_models):
            use_max_tokens = True
        # 如果模型名恰好是 "gpt-4"（不带后缀），也用旧参数
        elif self.model in ['gpt-4', 'gpt-4-32k-0613']:
            use_max_tokens = True
        
        # 设置参数
        if use_max_tokens:
            params["max_tokens"] = max_tokens
        else:
            # 新模型（gpt-4o, o1, gpt-5, 以及所有未来模型）使用 max_completion_tokens
            params["max_completion_tokens"] = max_tokens
        
        response = self.client.chat.completions.create(**params)
        return response.choices[0].message.content or ""

    def _chat_anthropic(
        self, system_prompt: str, user_message: str, temperature: float, max_tokens: int
    ) -> str:
        """调用 Anthropic API"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def chat_with_json_response(
        self,
        system_prompt: str,
        user_message: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """发送聊天请求并期望 JSON 响应

        Args:
            system_prompt: 系统提示
            user_message: 用户消息
            temperature: 温度参数，默认使用实例的default_temperature
            max_tokens: 最大token数，默认使用实例的default_max_tokens

        Returns:
            解析后的 JSON 对象
        """
        # 在系统提示中强调返回 JSON
        enhanced_system_prompt = (
            f"{system_prompt}\n\n"
            "重要：你必须返回有效的 JSON 格式。不要包含任何其他文本，只返回 JSON。"
        )

        response_text = self.chat(enhanced_system_prompt, user_message, temperature, max_tokens)

        # 尝试提取 JSON
        return self._extract_json(response_text)

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """从文本中提取 JSON

        Args:
            text: 包含 JSON 的文本

        Returns:
            解析后的 JSON 对象
        """
        # 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试查找 JSON 代码块
        import re

        json_pattern = r"```json\s*(\{.*?\})\s*```"
        matches = re.findall(json_pattern, text, re.DOTALL)
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass

        # 尝试查找任何代码块
        code_pattern = r"```\s*(\{.*?\})\s*```"
        matches = re.findall(code_pattern, text, re.DOTALL)
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass

        # 尝试查找第一个 JSON 对象
        json_obj_pattern = r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}"
        matches = re.findall(json_obj_pattern, text, re.DOTALL)
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue

        raise ValueError(f"无法从响应中提取有效的 JSON:\n{text}")

