"""Run reproducible retrieval experiments. Live calls require an explicit flag."""
import _path
import argparse
from collections import Counter
from pathlib import Path
import json
from statistics import median
import subprocess
import sys
import time
import numpy as np
from tutor import config as cfg
from tutor.corpus import load_corpus, load_questions
from tutor.retrieval.bm25 import BM25Retriever, tokenize
from tutor.retrieval.dense import DenseRetriever, HybridRetriever, SentenceTransformerEncoder
from tutor.eval.retrieval_metrics import evaluate_retriever
from write_questions import FILE

OUT = cfg.OUTPUT_DIR
FIXED = cfg.DATA_DIR / "corpus_fixed.jsonl"
QUERIES = [
    "fenwick tree prefix sum",
    "how do I order tasks so each comes after the ones it depends on",
    "can I paint a graph with two colours",
    "KMP prefix function",
    "how can I tell whether two students belong to the same club after merging clubs",
]

def run(*args):
    subprocess.run([sys.executable, *map(str, args)], cwd=cfg.ROOT, check=True)

def table(columns, rows):
    def line(values):
        return "| " + " | ".join(str(v).replace("|", "/") for v in values) + " |"
    return "\n".join([line(columns), line(["---"] * len(columns)), *map(line, rows)])

def speed_and_library(bm):
    from rank_bm25 import BM25Okapi
    index = bm.bm25
    lib = BM25Okapi([tokenize(c.index_text()) for c in bm.chunks])
    def slow(tokens):
        scores = np.zeros(index.N)
        for token in tokens:
            for i, counts in enumerate(index.tfs):
                tf = counts[token]
                if tf:
                    scores[i] += index.idf[token] * tf * (index.k1 + 1) / (tf + index.penalty[i])
        return scores
    elapsed = []
    rows = []
    for query in QUERIES:
        tokens = tokenize(query)
        np.testing.assert_allclose(slow(tokens), index.score(tokens))
        times = []
        for fn in (slow, index.score):
            start = time.perf_counter()
            for _ in range(10):
                np.argsort(-fn(tokens), kind="stable")[:5]
            times.append((time.perf_counter() - start) * 100)
        elapsed.append(times)
        rows.append([query] + [", ".join(bm.chunks[i].id for i in np.argsort(-s, kind="stable")[:5])
                              for s in (index.score(tokens), lib.get_scores(tokens))])
    a, b = np.mean(elapsed, axis=0)
    return (f"Mean scoring and sorting time over 50 searches in ms. Loop {a:.3f}, indexed {b:.3f}, ratio {a/b:.2f}×. "
            "Both versions produced equal scores on these queries. BM25Okapi floors negative IDF values using a fraction of mean IDF. "
            "Our log1p formula gives even common words a small positive weight.\n\n" +
            table(["Query", "Custom top five", "BM25Okapi top five"], rows))

def metrics(results):
    return table(["Method", "R@1", "R@3", "R@5", "R@10", "MRR@10"],
                 [[key] + [f"{v:.3f}" for v in res["summary"].values()] for key, res in results.items()])

def evaluate(chunks, fixed, questions, mine, extra):
    bm = BM25Retriever(chunks)
    dense = DenseRetriever(chunks, SentenceTransformerEncoder(cfg.EMBED_MODEL),
                           cfg.EMB_CACHE_DIR, cfg.EMBED_QUERY_PREFIX)
    engines = dict(bm25=bm, dense=dense, hybrid=HybridRetriever(bm, dense))
    results = {k: evaluate_retriever(v, questions) for k, v in engines.items()}
    (OUT/"retrieval_eval.json").write_text(json.dumps(results, indent=2))
    parts = ["## Task 1 · Chunking",
             table(["Method", "Count", "Min", "Median", "Max"],
                   [[name, len(sizes), min(sizes), median(sizes), max(sizes)]
                    for name, group in [("Fixed", fixed), ("Headings", chunks)]
                    for sizes in [[len(c.text) for c in group]]]),
             "Keeping fenced code together preserves context even if a block exceeds 2,500 characters."]
    broken = next((c for c in fixed if c.text.count('```') % 2), None)
    if broken:
        parts.append(f"Inspect {broken.id}. Its unmatched code fence suggests the snippet may lack context.")
    parts += ["## Task 2 · BM25", speed_and_library(bm),
              "## Task 3 · Search examples", f"Model {cfg.EMBED_MODEL}. Cached matrices depend on model, IDs and indexed text.",
              table(["Query", "BM25 top three", "Dense top three"],
                    [[q] + [", ".join(c.id for c, _ in r.search(q, 3)) for r in (bm, dense)] for q in QUERIES]),
              f"## Task 4 · All {len(questions)} questions", metrics(results)]
    if mine:
        parts += ["### Personal set", metrics({k: evaluate_retriever(r, mine) for k,r in engines.items()})]
    else:
        parts.append("Mentor set only. Add your questions and rerun before submission.")
    parts += ["### Chunk boundaries", metrics({"Heading BM25": results["bm25"],
              "Fixed BM25": evaluate_retriever(BM25Retriever(fixed), questions),
              "Heading dense":results["dense"],
              "Fixed dense":evaluate_retriever(DenseRetriever(fixed, dense.encoder, cfg.EMB_CACHE_DIR, cfg.EMBED_QUERY_PREFIX), questions)})]
    grid = {}
    for k1 in (0.9, 1.2, 1.5, 2.0):
        for b in (0.3, 0.5, 0.75, 1.0):
            grid[f"k1={k1}, b={b}"] = evaluate_retriever(BM25Retriever(chunks, k1, b), questions)
    best = max(grid, key=lambda name: grid[name]["summary"]["recall@5"])
    parts += ["### BM25 tuning", metrics(grid), f"First maximum at {best}. This is an in-sample comparison."]
    if extra:
        bge = DenseRetriever(chunks, SentenceTransformerEncoder("BAAI/bge-small-en-v1.5"),
                             cfg.EMB_CACHE_DIR, "Represent this sentence for searching relevant passages: ")
        parts += ["### Model comparison", metrics({cfg.EMBED_MODEL: results["dense"],
                                                   "BGE small": evaluate_retriever(bge, questions)})]
    paired = [(a["recall@5"], b["recall@5"]) for a,b in zip(results["hybrid"]["rows"], results["dense"]["rows"])]
    parts += [f"Hybrid had higher R@5 on {sum(a>b for a,b in paired)} questions. Dense led on {sum(a<b for a,b in paired)}. "
              "Ranks count chunks, and repeated articles do not increase recall. MRR uses the first correct rank within ten."]
    winner = max(results, key=lambda n:(results[n]["summary"]["recall@5"], results[n]["summary"]["mrr"]))
    misses = [r for r in results[winner]["rows"] if r["recall@5"] < 1]
    categories = Counter("partial coverage" if r["recall@5"] else "first hit at 6–10" if r["rr"] else "no hit in ten" for r in misses)
    parts += [f"Highest R@5 with MRR tie-break: {winner}. Incomplete results: {len(misses)}. {dict(categories)}"]
    lookup = {c.id:c for c in chunks}
    notes = []
    for name, group in results.items():
        for r in group["rows"]:
            if r["recall@5"] < 1:
                notes += [f"## {name} · {r['id']} · {r['question']}", f"Gold {r['gold_docs']}\n\nReturned {r['retrieved'][:5]}"]
                for cid in r["top_chunks"]:
                    notes += [cid, lookup[cid].index_text()[:600]]
    (OUT/"misses.md").write_text("\n\n".join(notes))
    (OUT/"measurements.md").write_text("\n\n".join(parts))
    print(metrics(results))
    return engines

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="Run Task 0 and baseline comparison with Groq")
    ap.add_argument("--advanced", action="store_true", help="Also compare BGE and extra prompt variants")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    run("-m", "pytest", "tests/week1")
    run("scripts/fetch_corpus.py")
    run("scripts/build_corpus.py")
    run("scripts/build_corpus.py", "--fixed", "--out", FIXED)
    run("benchmark/validate.py")
    questions = load_questions()
    mine = [q for q in questions if q["_file"].split(":")[0] == FILE.name]
    if len(mine) != 10:
        print("Personal benchmark incomplete. Using the other files only.")
        questions = [q for q in questions if q not in mine]
        mine = []
    if args.live:
        run("setup/verify_setup.py", "--llm")
        from week1_live import task0, compare
        task0()
    engines = evaluate(load_corpus(), load_corpus(FIXED), questions, mine, args.advanced)
    if args.live and mine:
        compare(engines, mine, args.advanced)
    report = cfg.ROOT / "reports/week1.md"
    draft = report.read_text()
    start, end = "<!-- generated start -->", "<!-- generated end -->"
    if start in draft and end in draft:
        include = ["task0.md"] if args.live else []
        include += ["measurements.md"]
        if args.live and mine:
            include += ["rag_stats.md"]
        data = "\n\n".join((OUT/name).read_text() for name in include)
        report.write_text(draft.split(start)[0] + start + "\n\n" + data + "\n\n" + end + draft.split(end)[-1])
    print("Results saved in outputs/ and reports/week1.md. Review the answers and fill the discussion.")

if __name__ == "__main__":
    main()
