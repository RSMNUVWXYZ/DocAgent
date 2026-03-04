"""
配置模块 - 统一管理模型配置
支持多种 LLM 提供商（OpenAI、豆包等）
"""
import os
from typing import Optional
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 加载环境变量
load_dotenv()


class LLMConfig:
    """LLM 配置管理器"""

    @staticmethod
    def get_llm(
        temperature: float = 0.0,
        model: Optional[str] = None
    ) -> ChatOpenAI:
        """
        获取配置好的 LLM 实例

        Args:
            temperature: 生成温度
            model: 指定模型（可选，默认从环境变量读取）

        Returns:
            配置好的 ChatOpenAI 实例
        """
        provider = os.getenv('MODEL_PROVIDER', 'openai').lower()

        if provider == 'doubao':
            return LLMConfig._get_doubao_llm(temperature, model)
        elif provider == 'openai':
            return LLMConfig._get_openai_llm(temperature, model)
        else:
            raise ValueError(f"不支持的模型提供商: {provider}")

    @staticmethod
    def _get_doubao_llm(temperature: float, model: Optional[str]) -> ChatOpenAI:
        """配置豆包模型"""
        api_key = os.getenv('DOUBAO_API_KEY')
        base_url = os.getenv('DOUBAO_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3')
        model_name = model or os.getenv('DOUBAO_MODEL')

        if not api_key:
            raise ValueError("未配置 DOUBAO_API_KEY，请在 .env 文件中设置")

        if not model_name:
            raise ValueError("未配置 DOUBAO_MODEL，请在 .env 文件中设置端点 ID")

        return ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=temperature,
        )

    @staticmethod
    def _get_openai_llm(temperature: float, model: Optional[str]) -> ChatOpenAI:
        """配置 OpenAI 模型"""
        api_key = os.getenv('OPENAI_API_KEY')
        model_name = model or os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')

        if not api_key:
            raise ValueError("未配置 OPENAI_API_KEY，请在 .env 文件中设置")

        return ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            temperature=temperature,
        )


def get_llm_for_rag(temperature: float = 0.0) -> ChatOpenAI:
    """
    便捷函数：获取用于 RAG 的 LLM

    Args:
        temperature: 生成温度（默认 0.0，更确定性）

    Returns:
        配置好的 LLM 实例
    """
    return LLMConfig.get_llm(temperature=temperature)


def get_llm_for_tools(temperature: float = 0.0) -> ChatOpenAI:
    """
    便捷函数：获取用于工具调用的 LLM

    Args:
        temperature: 生成温度

    Returns:
        配置好的 LLM 实例
    """
    return LLMConfig.get_llm(temperature=temperature)


def get_current_provider() -> str:
    """
    获取当前配置的模型提供商

    Returns:
        提供商名称（'openai' 或 'doubao'）
    """
    return os.getenv('MODEL_PROVIDER', 'openai').lower()


def get_model_info() -> dict:
    """
    获取当前模型配置信息

    Returns:
        包含模型信息的字典
    """
    provider = get_current_provider()

    if provider == 'doubao':
        return {
            'provider': 'doubao',
            'model': os.getenv('DOUBAO_MODEL', 'unknown'),
            'base_url': os.getenv('DOUBAO_BASE_URL', 'unknown'),
            'api_key_configured': bool(os.getenv('DOUBAO_API_KEY'))
        }
    elif provider == 'openai':
        return {
            'provider': 'openai',
            'model': os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo'),
            'api_key_configured': bool(os.getenv('OPENAI_API_KEY'))
        }
    else:
        return {
            'provider': provider,
            'error': 'unsupported provider'
        }
