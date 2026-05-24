"""
AI сервис для чата.
 Поддерживает Claude (Anthropic) и GPT-4o (OpenAI) с автопереключением.

Проблема генераторов: Python генераторы «ленивые» — код внутри yield
выполняется только при итерации, не при вызове функции.
Поэтому try/except снаружи не ловит ошибки API внутри генератора.
Решение: один unified генератор с fallback внутри.
"""
import logging
from django.conf import settings

logger = logging.getLogger('apps.chat')


class AIService:
    """
    Абстракция над AI провайдерами.
    Основной:  Claude claude-sonnet-4-5 (Anthropic)
    Резервный: GPT-4o (OpenAI) — автоматически при любой ошибке Claude
    """

    @classmethod
    def get_response(
        cls,
        messages: list[dict],
        language: str = 'ru',
        stream: bool = False,
    ):
        """
        Получает ответ от AI.
        stream=False → возвращает str
        stream=True  → возвращает генератор str-чанков
        """
        system_prompt = (
            settings.LEGAL_SYSTEM_PROMPT_RU if language == 'ru'
            else settings.LEGAL_SYSTEM_PROMPT_UZ
        )

        if stream:
            # Для стриминга возвращаем unified генератор с fallback внутри
            return cls._stream_with_fallback(messages, system_prompt)
        else:
            return cls._text_with_fallback(messages, system_prompt)

    # ─── NON-STREAMING ────────────────────────────────────────────────

    @classmethod
    def _text_with_fallback(cls, messages: list[dict], system_prompt: str) -> str:
        """Обычный запрос — пробует Claude, при ошибке OpenAI."""
        # Пробуем Claude
        if settings.ANTHROPIC_API_KEY:
            try:
                return cls._claude_text(messages, system_prompt)
            except Exception as e:
                logger.warning(f"Claude недоступен: {e}. Переключаемся на GPT-4o")

        # Резерв — OpenAI
        if settings.OPENAI_API_KEY:
            try:
                return cls._openai_text(messages, system_prompt)
            except Exception as e:
                logger.error(f"OpenAI недоступен: {e}")

        raise RuntimeError("Оба AI провайдера недоступны")

    @classmethod
    def _claude_text(cls, messages: list[dict], system_prompt: str) -> str:
        """Claude — обычный запрос."""
        import anthropic
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model='claude-sonnet-4-5',
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        )
        return resp.content[0].text

    @classmethod
    def _openai_text(cls, messages: list[dict], system_prompt: str) -> str:
        """OpenAI — обычный запрос."""
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=settings.AI_FALLBACK_MODEL,
            max_tokens=4096,
            messages=[{'role': 'system', 'content': system_prompt}] + messages,
        )
        return resp.choices[0].message.content

    # ─── STREAMING ────────────────────────────────────────────────────

    @classmethod
    def _stream_with_fallback(cls, messages: list[dict], system_prompt: str):
        """
        Unified streaming генератор с автоматическим fallback.
        Ключевое отличие от предыдущей версии: fallback происходит
        ВНУТРИ генератора, а не снаружи — иначе ошибки Claude
        возникают уже при итерации и не перехватываются.
        """
        # Пробуем Claude streaming
        if settings.ANTHROPIC_API_KEY:
            try:
                yield from cls._claude_stream(messages, system_prompt)
                return  # Claude отработал успешно — выходим
            except Exception as e:
                logger.warning(f"Claude streaming недоступен: {e}. Переключаемся на GPT-4o")

        # Резервный OpenAI streaming
        if settings.OPENAI_API_KEY:
            try:
                yield from cls._openai_stream(messages, system_prompt)
                return
            except Exception as e:
                logger.error(f"OpenAI streaming недоступен: {e}")

        raise RuntimeError("Оба AI провайдера недоступны")

    @classmethod
    def _claude_stream(cls, messages: list[dict], system_prompt: str):
        """Claude — streaming генератор."""
        import anthropic
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        with client.messages.stream(
            model='claude-sonnet-4-5',
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                yield text

    @classmethod
    def _openai_stream(cls, messages: list[dict], system_prompt: str):
        """OpenAI — streaming генератор."""
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=settings.AI_FALLBACK_MODEL,
            max_tokens=4096,
            messages=[{'role': 'system', 'content': system_prompt}] + messages,
            stream=True,
        )
        for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta