"""Check that your setup works.

Usage:   python setup/verify_setup.py            (fast checks)
         python setup/verify_setup.py --llm      (also sends one tiny request to your LLM)
         python setup/verify_setup.py --embed    (also downloads and runs the embedding model)
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
ok = True


def check(name, fn):
    global ok
    try:
        msg = fn()
        print(f"✅ {name}" + (f": {msg}" if msg else ""))
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"❌ {name}: {type(e).__name__}: {e}")


def python_version():
    v = sys.version_info
    assert v >= (3, 10), f"Python {v.major}.{v.minor} found, need 3.10 or newer"
    return f"{v.major}.{v.minor}.{v.micro}"


def imports():
    import numpy, openai, dotenv, pytest  # noqa: F401,E401
    return "numpy, openai, python-dotenv, pytest"


def sentence_transformers():
    import sentence_transformers as st
    return st.__version__


def env_file():
    assert (ROOT / ".env").exists(), "no .env file. Run: cp .env.example .env  and fill it in"
    from tutor import config
    assert config.LLM_MODEL, "LLM_MODEL is empty in .env"
    if "localhost" not in config.LLM_BASE_URL:
        assert config.LLM_API_KEY and config.LLM_API_KEY != "paste-your-key-here", \
            "LLM_API_KEY is not filled in"
    return f"{config.LLM_BASE_URL}  model={config.LLM_MODEL}"


def git():
    import shutil
    assert shutil.which("git"), "git not found"
    return None


def llm_call():
    from tutor import llm
    try:
        reply = llm.chat([{"role": "user", "content": "Reply with just the word: pong"}], max_tokens=512, low_effort=True)
    except NotImplementedError:
        return "skipped: you haven't written chat() yet (that's Task 0!)"
    if not reply.strip():
        raise RuntimeError(f"Blank verification reply, finish reason {llm.LOG[-1].get('finish_reason')}")
    return f"model replied {reply.strip()!r}"


def embed():
    from tutor import config
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(config.EMBED_MODEL)
    v = m.encode(["binary search"])
    return f"{config.EMBED_MODEL} -> vector of {v.shape[1]} numbers"


check("Python version", python_version)
check("Core packages", imports)
check("sentence-transformers", sentence_transformers)
check("git", git)
check(".env settings", env_file)
if "--llm" in sys.argv:
    check("LLM call", llm_call)
if "--embed" in sys.argv:
    check("Embedding model", embed)

print("\nAll good! Head to week1/README.md" if ok else "\nFix the ❌ lines above (see setup/setup_guide.md).")
sys.exit(0 if ok else 1)
