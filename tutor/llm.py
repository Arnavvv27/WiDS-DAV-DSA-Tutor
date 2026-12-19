"""A thin wrapper around any OpenAI-compatible chat API.

Every LLM call in this project goes through `chat()`. Keeping it in one place means
that later we can log cost/latency, cache answers or swap providers in one line.
"""
from __future__ import annotations

import time

from tutor import config

_client = None
LOG = []


def get_client():
    """Create the API client once and reuse it."""
    global _client
    if _client is None:
        from openai import OpenAI

        if not config.LLM_API_KEY and "localhost" not in config.LLM_BASE_URL:
            raise RuntimeError(
                "LLM_API_KEY is not set. Copy .env.example to .env and fill it in "
                "(see setup/setup_guide.md)."
            )
        _client = OpenAI(max_retries=0, timeout=60, base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY or "ollama")
    return _client


def chat(messages: list[dict], model: str | None = None, temperature: float = 0.0,
         max_tokens: int = 800, retries: int = 3, low_effort: bool = False) -> str:
    """Send a list of chat messages and return the assistant's reply as a string.

    messages: e.g. [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
    """
    model = model or config.LLM_MODEL
    if not model:
        raise RuntimeError("LLM_MODEL is not set in your .env")
    client = get_client()
    options = {}
    if low_effort and model.startswith("openai/gpt-oss-"):
        options["extra_body"] = {"reasoning_effort": "low"}
    started = time.perf_counter()
    for attempt in range(max(1, retries)):
        try:
            response = client.chat.completions.create(
                messages=messages, model=model, temperature=temperature, max_tokens=max_tokens, **options
            )
            break
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            if attempt + 1 >= retries or (status and status < 500 and status not in (408, 409, 429)):
                raise
            time.sleep(5 * 2 ** attempt)

    usage = getattr(response, "usage", None)
    LOG.append(dict(model=model, latency=time.perf_counter() - started,
                    finish_reason=getattr(response.choices[0], "finish_reason", None),
                    reasoning_effort="low" if options else "default",
                    prompt_tokens=getattr(usage, "prompt_tokens", None),
                    completion_tokens=getattr(usage, "completion_tokens", None)))
    return response.choices[0].message.content or ""


def summary():
    n = len(LOG)
    avg = sum(row["latency"] for row in LOG) / max(1, n)
    tokens = sum((row[key] or 0) for row in LOG for key in ("prompt_tokens", "completion_tokens"))
    print(f"{n} calls, {avg:.2f}s average, {tokens} reported tokens")


def ask(question: str, system: str = "You are a helpful tutor for data structures and algorithms.") -> str:
    """Convenience: one question in, one answer out."""
    return chat([{"role": "system", "content": system}, {"role": "user", "content": question}])
