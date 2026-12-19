"""Save each successful request locally so interrupted experiments can resume."""
import hashlib
import json
import time
from tutor import config, llm, rag

OUT = config.OUTPUT_DIR

def request(messages, temperature=0, repeat=0):
    cache = OUT/"calls"
    cache.mkdir(exist_ok=True, parents=True)
    payload = [config.LLM_BASE_URL, config.LLM_MODEL, messages, temperature, repeat]
    key = hashlib.sha256(json.dumps(payload).encode()).hexdigest()
    path = cache / (key + ".json")
    if path.exists():
        saved = json.loads(path.read_text())
        if saved.get("answer", "").strip():
            return saved
        print("Retrying blank cached reply", key[:8], flush=True)

    print("Calling", config.LLM_MODEL, key[:8], flush=True)
    started = time.perf_counter()
    budget = 800
    for attempt in range(8):
        try:
            answer = llm.chat(messages, temperature=temperature, max_tokens=budget, retries=1,
                              low_effort=budget > 800)
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            if attempt == 7 or (status is not None and status not in (408, 409, 429) and status < 500):
                raise
            if status == 429:
                import re
                detail = str(exc).lower()
                if "per day" in detail or "too large" in detail:
                    raise
                headers = getattr(getattr(exc, "response", None), "headers", {})
                hint = headers.get("retry-after", "")
                match = re.search(r"try again in ([0-9.]+)s", detail)
                seconds = float(hint) if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", hint) else 0
                if match:
                    seconds = max(seconds, float(match[1]))
                delay = max(10, seconds + 3) if seconds else 65
            else:
                delay = min(60, 5 * 2**attempt)
            print(f"Waiting {delay:.1f}s before retrying {key[:8]} ({type(exc).__name__})", flush=True)
            time.sleep(delay)
            continue
        if not answer.strip():
            meta = llm.LOG[-1]
            print(f"Blank reply at {budget} tokens. Finish reason {meta.get('finish_reason')}, "
                  f"completion tokens {meta.get('completion_tokens')}", flush=True)
            if budget >= 3200:
                raise RuntimeError(f"Still blank for {key[:8]}. No empty answer saved.")
            budget *= 2
            print(f"Retrying with {budget} tokens and low effort for GPT-OSS.", flush=True)
            tokens = (meta.get("prompt_tokens") or 0) + (meta.get("completion_tokens") or 0)
            time.sleep(max(10, tokens / 120))
            continue
        row = dict(answer=answer, **llm.LOG[-1])
        row["latency"] = time.perf_counter() - started
        row["max_tokens"] = budget
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(row))
        tmp.replace(path)
        # Pace new replies according to actual usage, allowing headroom below 8000 TPM.
        used = (row.get("prompt_tokens") or 0) + (row.get("completion_tokens") or 0)
        time.sleep(max(3, used * 60 / 7200))
        return row
    raise RuntimeError("Retry limit reached. Completed replies are saved.")

def task0():
    questions = [
        "Why does binary search take logarithmic time?",
        "How does a queue decide which element to remove?",
        "Does the absence of negative cycles make standard label-setting Dijkstra safe?",
        "What is the tight time bound for bottom-up binary heap construction and why?",
        "What happens to equal letters in Duval's Lyndon factorization algorithm?",
        "Which three types of precomputed results does a sqrt tree combine for a range query?",
    ]
    tutor = "You are a helpful tutor for data structures and algorithms."
    records = []
    def ask(q, system=tutor, t=0, repeat=0):
        messages = [dict(role="system", content=system), dict(role="user", content=q)]
        row = request(messages, t, repeat)
        records.append(row)
        return f"### {q}\n\n{system} · temperature {t} · trial {repeat+1}\n\n{row['answer']}"
    details = [ask(q) for q in questions]
    details += [ask("Explain two pointers", s) for s in ("Teach a first-year student in five sentences with an example.", "You are a pirate.")]
    stats = []
    for t in (0, 1):
        details += [ask("Explain binary search with a short analogy.", t=t, repeat=i) for i in range(3)]
        stats.append(f"At temperature {t}, {len(set(r['answer'] for r in records[-3:]))} distinct replies in three trials.")
    n = len(records)
    tokens = sum((r[k] or 0) for r in records for k in ("prompt_tokens","completion_tokens"))
    (OUT/"task0_answers.md").write_text("\n\n".join(details))
    (OUT/"task0.md").write_text(f"## Task 0 · {config.LLM_MODEL}\n\n{n} requests with mean latency "
        f"{sum(r['latency'] for r in records)/n:.2f} seconds and {tokens/n:.1f} reported tokens per call. " + " ".join(stats))

def compare(engines, mine, advanced):
    extras = ["How do I tune a ukulele?", "What causes an aircraft wing to stall?",
              "Why does bread rise?", "How do I center a div in CSS?", "How does a piano pedal work?"]
    variants = [("bm25", 5, True)]
    if advanced:
        variants += [("bm25", 5, False), ("bm25", 2, True), ("bm25", 10, True),
                     ("dense", 5, True), ("hybrid", 5, True)]
    stats = ["## Task 5 · Citation checks", "| Search | k | Refusal rule | Cited /10 | Invalid /10 | Abstained /10 | Exact refusals outside notes /5 |",
             "|---|---|---|---|---|---|---|"]
    for name, k, rule in variants:
        lines, sources = [], []
        cited = invalid = refused = outside = 0
        for i, q in enumerate(mine + [dict(question=x, id=f"outside-{j}") for j,x in enumerate(extras, 1)]):
            question = q["question"]
            chunks = [c for c,_ in engines[name].search(question, k)]
            msg = rag.build_messages(question, chunks)
            if not rule:
                msg[0]["content"] = "\n".join(line for line in msg[0]["content"].splitlines() if rag.NOT_FOUND not in line)
            answer = request(msg)["answer"]
            check = rag.check_citations(answer, len(chunks))
            title = f"## {q['id']} · {question}"
            lines.append(title)
            if i < len(mine):
                plain = request([dict(role="system",content="You are a helpful tutor for data structures and algorithms."),
                                 dict(role="user",content=question)])["answer"]
                lines += ["Reference · " + q["reference_answer"], "### Plain LLM", plain]
                cited += check["has_citation"]
                invalid += bool(check["invalid"])
                refused += check["said_not_found"]
                sources += [title, answer, rag.format_sources(chunks)]
            else:
                outside += answer.strip().casefold() == rag.NOT_FOUND.casefold()
            lines += ["### RAG", answer, " · ".join(f"[S{j}] {c.id}" for j,c in enumerate(chunks,1)),
                      str(check), "**My verdict** — "]
        stats.append(f"| {name} | {k} | {rule} | {cited} | {invalid} | {refused} | {outside} |")
        label = f"{name}_{k}_{rule}"
        summary = f"{name}, k={k}, rule={rule}. Of ten answers, {cited} cited sources, {invalid} had invalid numbers and {refused} abstained. Exact refusals on unrelated questions {outside}/5."
        target = OUT/("baseline_vs_rag.md" if label == "bm25_5_True" else label + ".md")
        content = "\n\n".join(["# Plain LLM vs RAG", summary] + lines)
        if target.exists() and target.read_text() != content:
            target = target.with_suffix(".new.md")
        target.write_text(content)
        (OUT/(label + "_sources.md")).write_text("\n\n".join(sources))
        (OUT/"rag_stats.md").write_text("\n".join(stats))
        print(summary)
