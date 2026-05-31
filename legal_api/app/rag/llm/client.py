"""Configurable LLM client: Anthropic (Claude) or OpenAI."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, AsyncGenerator

if TYPE_CHECKING:
    from app.rag.config import LegalRagConfig

logger = logging.getLogger(__name__)


class LegalLLMClient:
    def __init__(self, config: "LegalRagConfig") -> None:
        self._cfg = config
        self._provider = config.LLM_PROVIDER
        self._initialized = False
        self._model = ""

    def _ensure_initialized(self) -> None:
        if self._initialized:
            return
        if self._provider == "anthropic":
            if not self._cfg.ANTHROPIC_API_KEY:
                raise RuntimeError("ANTHROPIC_API_KEY not set")
            import anthropic  # type: ignore
            self._anthropic = anthropic.Anthropic(api_key=self._cfg.ANTHROPIC_API_KEY)
            self._model = self._cfg.ANTHROPIC_MODEL
        else:
            base_url = self._cfg.OPENAI_BASE_URL or None
            if not self._cfg.OPENAI_API_KEY and not base_url:
                raise RuntimeError("OPENAI_API_KEY not set")
            import openai  # type: ignore
            self._openai = openai.OpenAI(
                api_key=self._cfg.OPENAI_API_KEY or "ollama",
                base_url=base_url,
            )
            self._model = self._cfg.OPENAI_MODEL
        self._initialized = True

    @property
    def available(self) -> bool:
        try:
            self._ensure_initialized()
            return True
        except RuntimeError:
            return False

    async def generate(self, system: str, user: str) -> str:
        self._ensure_initialized()
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._generate_sync, system, user)

    def _generate_sync(self, system: str, user: str) -> str:
        try:
            if self._provider == "anthropic":
                resp = self._anthropic.messages.create(
                    model=self._model,
                    max_tokens=2048,
                    temperature=self._cfg.LLM_TEMPERATURE,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                )
                return resp.content[0].text
            else:
                resp = self._openai.chat.completions.create(
                    model=self._model,
                    temperature=self._cfg.LLM_TEMPERATURE,
                    max_tokens=2048,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                )
                return resp.choices[0].message.content or ""
        except Exception as e:
            logger.error("LLM generate error: %s", e)
            raise

    async def generate_stream(self, system: str, user: str) -> AsyncGenerator[str, None]:
        if self._provider == "anthropic":
            async for chunk in self._stream_anthropic(system, user):
                yield chunk
        else:
            async for chunk in self._stream_openai(system, user):
                yield chunk

    async def _stream_anthropic(self, system: str, user: str) -> AsyncGenerator[str, None]:
        import asyncio
        import queue as _queue

        q: _queue.Queue = _queue.Queue()
        sentinel = object()

        def _run() -> None:
            try:
                with self._anthropic.messages.stream(
                    model=self._model,
                    max_tokens=2048,
                    temperature=self._cfg.LLM_TEMPERATURE,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                ) as stream:
                    for text in stream.text_stream:
                        q.put(text)
            except Exception as e:
                q.put(e)
            finally:
                q.put(sentinel)

        loop = asyncio.get_event_loop()
        fut = loop.run_in_executor(None, _run)

        while True:
            item = await loop.run_in_executor(None, q.get)
            if item is sentinel:
                break
            if isinstance(item, Exception):
                raise item
            yield item

        await fut

    async def _stream_openai(self, system: str, user: str) -> AsyncGenerator[str, None]:
        import asyncio
        import queue as _queue

        q: _queue.Queue = _queue.Queue()
        sentinel = object()

        def _run() -> None:
            try:
                stream = self._openai.chat.completions.create(
                    model=self._model,
                    temperature=self._cfg.LLM_TEMPERATURE,
                    max_tokens=2048,
                    stream=True,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                )
                for chunk in stream:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        q.put(delta)
            except Exception as e:
                q.put(e)
            finally:
                q.put(sentinel)

        loop = asyncio.get_event_loop()
        fut = loop.run_in_executor(None, _run)

        while True:
            item = await loop.run_in_executor(None, q.get)
            if item is sentinel:
                break
            if isinstance(item, Exception):
                raise item
            yield item

        await fut

    async def extract_json(self, system: str, user: str) -> str:
        system_with_json = system + "\n\nRESPOND WITH VALID JSON ONLY. No markdown, no explanation."
        return await self.generate(system_with_json, user)
