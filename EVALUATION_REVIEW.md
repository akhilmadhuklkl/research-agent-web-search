# Real-run evaluation review

The first five provider-backed runs completed successfully after reducing the free-tier workload. They produced reports and JSON artifacts, but the audit showed too many low-context commercial, blog, and social sources in several result sets.

Quality actions taken:

- Discovery now keeps the six highest-ranked sources instead of retaining every result from every query.
- Official and academic domains receive the highest authority tier.
- Known primary sources receive the next tier.
- Social and low-context publishing platforms are down-ranked.
- Page and evidence failures remain visible in the run artifact.

The next evaluation pass should repeat the five questions and manually review whether the top six sources are authoritative and whether each important claim is correctly supported.

## Ranked rerun results

The five-question rerun completed successfully with the free-tier limits of three queries and four sources per query:

| Topic | Sources | Evidence | Conflicts | Failures | Duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAG benefits and limitations | 4 | 7 | 0 | 6 | 23s |
| Passkeys and passwords | 4 | 17 | 2 | 1 | 25s |
| Relational and document databases | 4 | 6 | 0 | 3 | 26s |
| Heat pumps in cold climates | 4 | 8 | 0 | 4 | 26s |
| Remote work and productivity | 4 | 2 | 0 | 5 | 11s |

The source reduction improved report focus substantially. Manual review is still required for source correctness: some topics continue to include commercial or low-context pages alongside primary sources. The remote-work run includes academic and institutional sources, while the heat-pump run includes OSTI; these should receive priority in citation review.
