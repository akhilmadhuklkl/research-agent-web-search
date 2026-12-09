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

## Manual citation review

- **Remote work:** The latest report's two claims are supported by the cited peer-reviewed study, which analyzes more than 48,000 employees and reports unchanged idea quantity but lower idea quality during work from home, followed by lower idea quantity during hybrid work.
- **Databases:** The latest claims are directionally consistent with MongoDB's official documentation, but the selected report citation is a secondary comparison article. Prefer first-party MongoDB and PostgreSQL documentation in a future rerun.
- **Passkeys:** The report surfaced two genuine disagreements about adoption and login-speed figures, but the cited pages are secondary sources. These numeric claims should be treated as provisional until replaced with FIDO, NIST, or vendor-primary sources.
- **Heat pumps:** The report contains useful thermodynamics claims, but most citations are commercial or low-context pages. Prefer government or laboratory sources such as OSTI and official energy-efficiency guidance.
- **RAG:** The report is concise after ranking, but its citations are mostly vendor or technical-blog pages. Numeric claims such as “reduces hallucinations by 35%” require a primary study or should be removed.

The MVP should therefore report source uncertainty honestly. Automated citation coverage is not the same as citation correctness; the manual review score for the current rerun is **partial**, not a passing claim of 95% correctness.

Final safeguards now exclude the lowest-context source tier from report candidates and reject numeric claims unless the cited passage contains the same numeric value.

## Final safeguarded rerun

| Topic | Sources | Evidence | Conflicts | Failures | Duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| RAG benefits and limitations | 4 | 7 | 0 | 7 | 23s |
| Passkeys and passwords | 4 | 14 | 0 | 2 | 43s |
| Relational and document databases | 4 | 4 | 0 | 4 | 15s |
| Heat pumps in cold climates | 4 | 4 | 0 | 4 | 20s |
| Remote work and productivity | 4 | 5 | 0 | 2 | 21s |

All five runs completed. Compared with the previous rerun, evidence is more concise and the pipeline is rejecting unsupported numeric claims. Remaining failures are recorded page/provider issues, not silent omissions. The local MVP is frozen for the deployment-deferred phase.
