from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.language_models.chat_models import BaseChatModel
from app.config import settings


def get_llm() -> BaseChatModel:
    provider = settings.LLM_PROVIDER.lower()

    if provider == "groq":
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in environment variables")
        return ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0.3,
            max_tokens=4096,
        )

    if provider == "together":
        if not settings.TOGETHER_API_KEY:
            raise ValueError("TOGETHER_API_KEY is not set in environment variables")
        try:
            from langchain_together import ChatTogether
        except ImportError:
            from langchain_community.chat_models import ChatTogether
        return ChatTogether(
            model=settings.TOGETHER_MODEL,
            api_key=settings.TOGETHER_API_KEY,
            temperature=0.3,
            max_tokens=4096,
        )

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in environment variables")
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.3,
            max_tokens=4096,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")
