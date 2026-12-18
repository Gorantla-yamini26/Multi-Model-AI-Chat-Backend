"""Offline streaming simulation using an async generator."""
import asyncio
from collections.abc import AsyncIterator


async def simulated_stream(chunks: list[str], interrupt_after: int | None = None) -> AsyncIterator[str]:
    for index, chunk in enumerate(chunks):
        if interrupt_after is not None and index >= interrupt_after:
            raise RuntimeError("Simulated stream interrupted.")
        await asyncio.sleep(0)  # Yield control to the event loop.
        yield chunk


async def collect_stream(chunks: list[str], interrupt_after: int | None = None) -> str:
    parts = []
    async for chunk in simulated_stream(chunks, interrupt_after):
        parts.append(chunk)
    return "".join(parts)
