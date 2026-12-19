"""A guided editor. Only typed answers go into the student's benchmark."""
import _path
import json
from tutor import config

IDEAS = [
    ("easy", "graphs", "graph/bipartite-check.md", "Two rival teams. How would an odd cycle affect your split?"),
    ("easy", "searching", "num_methods/binary_search.md", "Sorted scores with duplicates. Which positions delimit a tie?"),
    ("easy", "graphs", "graph/topological-sort.md", "Prerequisites. Why reverse DFS finishing order?"),
    ("medium", "data structures", "data_structures/fenwick.md", "Updating one reading. Which prefix sums can recover an interval?"),
    ("medium", "strings", "string/prefix-function.md", "KMP mismatch after a long match. What part can be reused?"),
    ("medium", "graphs", "graph/bellman_ford.md", "When can a relaxation pass be the last one?"),
    ("medium", "dynamic programming", "dynamic_programming/longest_increasing_subsequence.md", "Equal values. Why does strict versus nondecreasing matter?"),
    ("hard", "dynamic programming", "dynamic_programming/knapsack.md", "One copy per item. How might loop order accidentally allow reuse?"),
    ("hard", "data structures", "data_structures/segment_tree.md", "Delayed range assignments. What happens before descending to one child?"),
    ("hard", "data structures", "data_structures/disjoint_set_union.md", "Tracking parity when two components are joined by a new edge."),
]
USER = "Arnavvv27"
FILE = config.BENCHMARK_DIR / "concept_set" / f"{USER}.jsonl"

def read_answer(prompt, minimum):
    while True:
        value = input(prompt).strip()
        if len(value.split()) >= minimum:
            return value
        print("Please give a little more detail.")

if __name__ == "__main__":
    done = {json.loads(line)["id"] for line in FILE.read_text().splitlines() if line.strip()} if FILE.exists() else set()
    print("Describe the first three situations without naming the algorithm. Ctrl+C pauses between entries.")
    for n, (difficulty, topic, doc, idea) in enumerate(IDEAS, 1):
        key = f"{USER}-{n:02}"
        if key in done:
            continue
        path = config.RAW_DIR / "cp-algorithms/src" / doc
        print(f"\n{key}  {idea}\nCheck {path}")
        article = path.read_text()
        # Line numbers refer to the pinned course archive.
        ranges = [(9, 19), (41, 46), (38, 57), (137, 153), (76, 112),
                  (58, 80), (318, 326), (28, 56), (713, 740), (360, 390)]
        lo, hi = ranges[n-1]
        print("\n".join(article.splitlines()[lo-1:hi]))
        if input("Enter to write your question, or f for full article: ").strip() == "f":
            print(article)
        row = dict(id=key, author=USER, topic=topic, difficulty=difficulty, gold_docs=[doc],
                   question=read_answer("Your question: ", 5),
                   reference_answer=read_answer("Your answer in 1–3 sentences: ", 4))
        with FILE.open("a") as f:
            print(json.dumps(row, ensure_ascii=False), file=f)
    print(FILE)
