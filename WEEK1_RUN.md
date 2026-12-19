# Week 1 in Ubuntu

Start in the WSL clone with the virtual environment active. Keep your key in .env. The patch adds no secrets and never pushes anything.

## 1. Check the installation

Run these from the project root.

    python -m pytest tests/week1
    python setup/verify_setup.py --llm --embed
    python scripts/fetch_corpus.py

The second command uses one live API call and may download the embedding model. The third downloads the pinned CP-Algorithms articles. No need to rebuild a Windows environment.

## 2. Write the benchmark

The file week1/examples/pilot.jsonl contains AI-written practice examples. Keep it separate from your contribution. Change the scenarios and explain them in your own words. For multi-article answers, add every relevant path to gold_docs in your file.

    python scripts/write_questions.py
    python benchmark/validate.py concept_set/Arnavvv27.jsonl

The editor provides ten ideas from at least three topics, difficulty labels and document paths. Read the relevant passages and type your own questions and reference answers. Avoid algorithm names for at least the first three. Only use a proposed article if it really supports your answer. The editor saves each pair and skips completed IDs on restart. To correct an entry, edit benchmark/concept_set/Arnavvv27.jsonl directly. Keep one JSON object per line.

## 3. Measure

Choose a command. Run the basic live version first if you have limited quota.

    python scripts/week1_run.py
    python scripts/week1_run.py --live
    python scripts/week1_run.py --live --advanced

The first runs tests, fetches and chunks articles, validates questions and measures retrieval without sending prompts to Groq. It can run on mentor questions alone. The second adds one verification request, 14 Task 0 calls, ten plain answers, ten grounded answers and five unrelated questions. The third adds BGE and 75 more grounded calls, bringing a fresh full run to 115 requests including verification. The API receives questions and public passages. Check your quota. Rerun the same command after a temporary failure. Successful replies are reused from outputs/calls except the verification ping. The default encoder should be MiniLM for the BGE comparison. If downloads fail, check network access and free space. Do not share .env or raw authentication errors.

Keep edits outside the generated markers in reports/week1.md. Each run replaces the generated section with that run's metrics. Finish with the full command if you want all measurements included. The code uses the same message format as compare_baseline.py and adds checkpoints and source text. A changed baseline goes to baseline_vs_rag.new.md if an earlier comparison exists. Preserve your verdicts when merging them.

## 4. Interpret the run

Read outputs/task0_answers.md, outputs/misses.md, outputs/baseline_vs_rag.md and the source files in outputs/. The report lists the checks to complete. No automatic citation test proves that a source actually supports the claim. If all answers are accurate, try a more challenging question and report what actually happened.

- Chunking keeps headings and code together. A cut across two parts of an explanation can hide an answer from search.
- BM25 rewards rare matches, limits the value of repetitions and adjusts for document length. Only documents containing a query word need score updates.
- Normalized embeddings make the dot product a cosine similarity. Reciprocal rank fusion adds 1/(60 + rank) across lists so the retrievers need no common score scale.
- If the relevant articles are A and B, and the top three are X, A, A, Recall@3 is 1/2. The first correct rank is 2, so reciprocal rank is also 1/2. Repeated chunks still occupy positions.
- Check every cited sentence against the displayed source passage. An in-range source number alone proves nothing about the answer.

## 5. Submit separately

After review, start from the original clean starter commit on your fork. Confirm the only file staged for the benchmark branch is your JSONL. Save or commit any previously staged work separately first.

    git status --short
    git switch -c week1-benchmark
    git add benchmark/concept_set/Arnavvv27.jsonl
    git diff --cached --name-only
    git commit -m "Add ten DSA concept questions"
    git push -u origin week1-benchmark

On GitHub compare week1-benchmark with the course repository's default branch. Check Files changed contains just your JSONL before opening the pull request. If your fork already includes unrelated commits, use a clean branch based on the course default instead.

Return to your original branch and bring the question commit with you. The following assumes you have made no other branch switches since creating week1-benchmark.

    git switch -
    git cherry-pick week1-benchmark
    git add tutor/llm.py tutor/rag.py tutor/eval/retrieval_metrics.py tutor/retrieval/{bm25,chunker,dense}.py scripts/{week1_run,week1_live,write_questions}.py reports/week1.md WEEK1_RUN.md tests/week1/test_extra_checks.py week1/examples/pilot.jsonl
    git diff --cached --stat
    git commit -m "Build and evaluate Week 1 retrieval and cited answers"
    git push

Review the staged files before each commit. The starter ignores outputs/, data/, .env and .venv. Keep the comparison and verdicts locally and summarize your findings in the tracked report. Share your fork link with the mentor.
