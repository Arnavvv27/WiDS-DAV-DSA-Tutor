# Week 1 · Give the DSA tutor a memory

**Arnav Khobragade · Arnavvv27 · WiDS advanced track**

For a tutor that retrieves five passages, the strongest measured configuration was **MiniLM with fixed-size chunks**. It recovered 80.8% of the labeled articles on average across 20 questions. With heading-based chunks, hybrid search led at 77.5%. The live answer comparison finished for BM25 only, so these rankings describe search quality. Whether the same ranking holds for answer quality remains open.

## Setup and scope

- Ubuntu 24.04 on WSL2, Python 3.12.3, Sentence Transformers 6.3.0 and Groq GPT-OSS-20B. All 40 supplied tests and four additional checks passed.
- Tasks 0–4 cover the core code and advanced experiments below. Task 5 includes the core comparison and four BM25 settings. Groq reached 100 requests for the day during the dense run. Dense and hybrid answer comparisons are incomplete and excluded.
- The benchmark has ten mentor questions and ten personal entries across five topics. The validator accepted all 20. Question 01 had a trailing backslash during evaluation. The reviewed copy removes it. Scores below describe the original run.
- AI assistance was used for implementation, benchmark wording, analysis and report drafting. The measurements come from the recorded local run.

## Task 0 · What the model got wrong

The model explained logarithmic time by saying that the number of halvings needed to reach one was “exactly” log₂ n. For five elements, log₂ 5 is about 2.32, yet a search cannot make 2.32 comparisons. With inclusive bounds and a middle element tested on each iteration, five elements can require three comparisons. The worst case for n ≥ 1 is ⌊log₂ n⌋ + 1 iterations. The asymptotic answer was right, but the model treated the continuous formula as an exact integer count.

The first-year tutor prompt produced a sorted pair-sum example. It also described the two pointers as memory addresses even though its own code used integer indices. The pirate prompt produced a themed introduction followed by repeated words that made the explanation unusable. A style instruction can affect how much useful content fits in the response.

| Measurement | Observed |
|---|---:|
| Successful Task 0 calls | 14 |
| Mean latency | 3.56 s |
| Mean reported tokens per call | 655.5 |
| Distinct replies at temperature 0 | 2 of 3 |
| Distinct replies at temperature 1 | 3 of 3 |

Temperature zero reduced variation in these trials but did not guarantee identical replies. Several plain outputs ended mid-explanation. The runner retried empty replies with more tokens and lower reasoning effort. Nonempty replies could still be incomplete. The verdicts assess the text actually returned, so available output length may affect the comparison.

## Task 1 · Where to split an article

The pinned CP-Algorithms corpus contains 164 articles. Sizes are in characters.

| Split | Chunks | Minimum | Median | Maximum |
|---|---:|---:|---:|---:|
| Fixed, 1,000 with 100 overlap | 1,858 | 108 | 1,000 | 1,000 |
| Headings with size rules | 1,124 | 62 | 1,193 | 7,061 |

In `graph/dijkstra.md#f7`, the code stops after the check for an unreachable vertex, before the relaxation loop. The next chunk, `#f8`, starts inside selection logic and loses the initialization that explains the variables. A student retrieving only one piece may see the right article and still miss a necessary step.

The heading splitter ignores headings inside fenced code and merges short sections around a 300-character target. It splits long sections at paragraph breaks and preserves a single oversized block. That makes 2,500 a soft limit. Fixed chunks add 734 more search candidates, so this comparison also changes overlap and index size.

## Task 2 · BM25 from scratch

For “negative weights”, both terms occur in two of the three worked-example documents. Each has inverse document frequency ln(1.6). The scores are **0.96281, 1.03931 and 0**. The second document repeats “negative”. Its extra match outweighs the length penalty, but saturation keeps the second occurrence from doubling the contribution.

Over 50 searches, the loop averaged 0.803 ms and the NumPy inverted index averaged 0.038 ms including sorting. The recorded speedup was 21.27× using unrounded times. The scores matched on all five queries. The index only visits chunks containing the current term.

The custom formula gives frequent words small positive weights. BM25Okapi replaces negative IDFs with a fraction of the mean IDF. The custom version is easier to interpret for common terms because their weights change smoothly with frequency. Both variants returned the same first hit on these five queries.

## Task 3 · Keyword and meaning search

The table names the first article for each query. The last column counts shared chunk IDs between the two BM25 implementations in their first five results.

| Query | Custom BM25 | MiniLM | BM25 overlap |
|---|---|---|---:|
| Fenwick tree prefix sum | Fenwick | Fenwick | 4/5 |
| Put dependent tasks in order | Knapsack | Scheduling with completion times | 5/5 |
| Paint a graph with two colours | Tree painting | Tree painting | 4/5 |
| KMP prefix function | Prefix function | Prefix function | 5/5 |
| Same club after mergers | Segment intersection | Bipartite check | 5/5 |

Named techniques made good search terms. The prerequisite query instead matched “tasks” inside knapsack practice links. MiniLM understood scheduling but missed which constraint mattered. Both methods confused painting a tree with testing two-colourability.

On the longer mentor question about colouring adjacent vertices, MiniLM placed the bipartite article first and BM25 placed it sixth. On the road-building question BM25 ranked Prim first while MiniLM placed it fifth. The city-and-road wording in Prim’s introduction likely helped BM25.

The dense index normalizes each embedding so the dot product measures cosine similarity. Its cache depends on the encoder, chunk IDs and indexed text. Reciprocal rank fusion sums 1/(60 + rank) across the top 30 chunks from each retriever.

## Task 4 · Retrieval evaluation

Recall@k is the fraction of distinct labeled articles found in the first k chunks, averaged over questions. Repeated articles consume positions. MRR@10 uses the reciprocal rank of the first relevant result, or zero if none appears within ten.

### All 20 questions, heading chunks

| Method | R@1 | R@3 | R@5 | R@10 | MRR@10 |
| --- | --- | --- | --- | --- | --- |
| bm25 | 0.392 | 0.658 | 0.675 | 0.742 | 0.583 |
| dense | 0.650 | 0.717 | 0.758 | 0.833 | 0.766 |
| hybrid | 0.600 | 0.733 | 0.775 | 0.875 | 0.756 |

### Personal questions only

| Method | R@1 | R@3 | R@5 | R@10 | MRR@10 |
| --- | --- | --- | --- | --- | --- |
| bm25 | 0.400 | 0.700 | 0.700 | 0.700 | 0.533 |
| dense | 0.800 | 0.800 | 0.800 | 0.900 | 0.812 |
| hybrid | 0.700 | 0.900 | 0.900 | 0.900 | 0.783 |

Hybrid led MiniLM at five on two questions, trailed on one and tied on 17. Its overall advantage was just 1.7 percentage points. MiniLM had a higher MRR because the first useful article often appeared earlier. Twenty questions give little evidence that either advantage will generalize.

### Chunking experiment

| Method | R@1 | R@3 | R@5 | R@10 | MRR@10 |
| --- | --- | --- | --- | --- | --- |
| Heading BM25 | 0.392 | 0.658 | 0.675 | 0.742 | 0.583 |
| Fixed BM25 | 0.442 | 0.583 | 0.658 | 0.725 | 0.603 |
| Heading dense | 0.650 | 0.717 | 0.758 | 0.833 | 0.766 |
| Fixed dense | 0.667 | 0.733 | 0.808 | 0.833 | 0.804 |

Fixed chunks improved MiniLM Recall@5 by 5.0 percentage points but reduced BM25 by 1.7 points. Try fixed-size MiniLM first for retrieval, then check whether code fragments are complete before using them for tutoring.

### BM25 parameter sweep

Each cell is Recall@5 on the same 20 questions.

| k1 / b | 0.30 | 0.50 | 0.75 | 1.00 |
|---|---:|---:|---:|---:|
| 0.9 | .675 | .675 | .675 | .675 |
| 1.2 | .675 | .675 | .675 | .725 |
| 1.5 | .675 | .675 | .675 | .725 |
| 2.0 | .658 | .675 | .725 | .725 |

Four settings tied at .725. Of those, k1 = 2.0 and b = .75 had the highest MRR at .612, above the default .583. These settings were selected and measured on the same questions. A held-out set is needed to estimate improvement.

### Embedding models

| Method | R@1 | R@3 | R@5 | R@10 | MRR@10 |
| --- | --- | --- | --- | --- | --- |
| sentence-transformers/all-MiniLM-L6-v2 | 0.650 | 0.717 | 0.758 | 0.833 | 0.766 |
| BGE small | 0.500 | 0.592 | 0.758 | 0.858 | 0.644 |

BGE used the recommended query prefix. It recovered more articles by rank ten, but MiniLM placed the first relevant result earlier on average. For a five-source budget, MiniLM is the simpler choice here.

### Six incomplete hybrid results at five

Hybrid led the three default heading-based systems. All six of its incomplete cases are listed below. Fixed-size MiniLM is measured separately in the chunking experiment.

| Question | Observed result | Likely cause and next test |
|---|---|---|
| Arnavvv27-02 | Binary search absent through rank 10 | Counting tied scores pulled in inclusion–exclusion and range queries. Test a paraphrase emphasizing sorted boundaries. |
| mentors-02 | DSU first appeared at rank 8 | The friend-group query favored bipartite grouping and geometry. Add examples distinguishing connectivity from partitioning. |
| mentors-06 | Topological sorting first appeared at rank 6 | Machine scheduling and practice links displaced prerequisites. Exclude link lists and rerank for dependencies. |
| mentors-01 | Bellman–Ford retrieved twice, Dijkstra absent from five | Negative costs favored one algorithm. Test a per-article cap so competing methods can appear. |
| mentors-07 | Z and Rabin–Karp retrieved, prefix function missing | Suffix automata and wildcard matching consumed slots. Check whether other valid string-search answers should also receive credit. |
| mentors-08 | Prim retrieved, both Kruskal articles absent | Roads and cities also matched geometry and bridges. One valid solution still earns only one third of the gold coverage. |

Three queries had a topic or wording mismatch and three covered only part of a multi-article label. Among the first group, two recovered by rank ten. A useful next test would measure both article diversity and whether at least one passage fully answers the question.

## Task 5 · Answers and citations

The baseline used BM25, five passages and an explicit instruction to abstain. **Eight of ten answers cited a source, none used an invalid number and two abstained.** The other five questions were deliberately unrelated controls.

| Sources | Refusal rule | Cited /10 | Invalid numbers /10 | Standard abstentions /10 | Exact refusals /5 | Refusals by meaning /5 |
|---:|---|---:|---:|---:|---:|---:|
| 5 | On | 8 | 0 | 2 | 5 | 5 |
| 5 | Off | 7 | 0 | 0 | 0 | 5 |
| 2 | On | 6 | 0 | 4 | 5 | 5 |
| 10 | On | 7 | 0 | 2 | 5 | 5 |

Removing the rule changed the phrasing of every off-topic response. All five still said that the material was unavailable. For example, the wing-stall answer said the sources lacked information about aircraft stalls. Exact string matching would incorrectly suggest a total loss of refusal behaviour. On the course questions, removing the rule led to uncited answers for the rival and prerequisite examples.

Two passages missed the knapsack explanation at rank three. Five recovered it. Ten did not reduce abstentions further, and the knapsack response referred to sources without the required brackets. The parser also missed a nonstandard bracket style on the scores question with the rule off.

### Three answer comparisons

- **RAG helped on 08.** The plain reply stopped before explaining the loop direction. RAG linked the descending scan to avoiding repeated use of a single item. In code the scan must stop at the item weight.
- **Plain helped on 03.** It explained why finishing dependents first reverses the prerequisite order. BM25 returned unrelated material and the tutor abstained. The graph must be acyclic.
- **Grounding failed on 02.** The answer correctly subtracted score boundaries for an ascending list. The cited segment-tree fragment discussed fractional cascading. A plausible answer carried a valid citation number without sufficient evidence.

### Citation review

Ten statements were checked against the actual five-passage BM25 excerpts. A trailing citation was interpreted as applying to the explanation immediately before it. A direct consequence of a cited formula counts as supported. This is an AI-assisted sample for personal verification, not a blind estimate of all claims.

| Question | Source | Claim checked | Supported? |
|---|---|---|---|
| 02 | S1 | Two boundaries count all 70s in logarithmic time | No. The excerpt covers a first qualifying element across lists, without the counting argument. |
| 04 | S2 | The two-argument Fenwick sum subtracts prefixes | Yes. Both prefix calls appear in the implementation. |
| 05 | S1 | KMP reuses the longest admissible suffix that matches a prefix | Yes. The overlap argument explains why it can skip rechecking. |
| 06 | S2 | Phase i covers shortest paths with at most i edges | Yes. This is the induction claim. It does not establish detection of unreachable negative cycles. |
| 07 | S4 | Relaxing the strict predecessor test permits equal values | Yes. This follows from the displayed DP condition. |
| 07 | S2, S5 | Upper-bound insertion lets equal values stay in the same pile | No. In the usual tails representation, repeated equal values can occupy successive positions. |
| 08 | S3 | Descending capacity reads the previous item’s state | Yes. The transition explicitly requires that state. |
| 09 | S1 | Skipping propagation risks stale values on the right | Yes. The example describes exactly this case. |
| 09 | S1 | Pushing updates along the descent preserves logarithmic cost | Yes. The source limits propagation to the necessary descent. |
| 10 | S1 | Root parity is x XOR y XOR 1 | Yes. The extra edge contributes one. |

**Eight of ten sampled statements were supported.** The citation-number checker could not detect either unsupported claim. The separate answer comparison includes judgments for each example. Several incomplete plain answers limit how strongly those judgments can be attributed to retrieval.

## Reflection and mentor discussion

The most surprising result was that the refusal metric fell from five to zero even though every unrelated question still received a refusal. The main uncertainty is how much credit a search system deserves when one article is sufficient but the benchmark lists three.

1. Should an answerable question with multiple acceptable methods also be scored using a first-hit metric?
2. Would limiting repeated articles improve coverage without removing useful consecutive code passages?
3. How should an evaluation distinguish a correctly reasoned answer with weak evidence from a factual error?
