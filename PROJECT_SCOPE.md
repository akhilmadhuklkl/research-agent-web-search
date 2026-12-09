# Project Scope and Success Criteria

## Project purpose

Research Agent with Web Search is a learning-focused AI Engineering project that helps a user investigate a question using current web sources. The system will search for relevant pages, extract evidence from those pages, and produce a short Markdown report in which important claims link back to their sources.

The project is designed to teach and demonstrate a trustworthy research workflow around a language model. It is not intended to replace professional researchers, fact-checkers, or subject-matter experts.

## User problem

Finding reliable information manually takes time. A normal chatbot can also provide an answer without showing where its claims came from. This project addresses both problems by combining web search, page processing, evidence extraction, citation validation, and report generation in one transparent workflow.

## Target user

The initial target user is a learner, developer, or knowledge worker who wants a concise starting report for a research question and wants to inspect the supporting sources.

## MVP definition

The minimum viable product must allow a user to:

1. Enter a research question.
2. Generate several focused search queries.
3. Search the web through a configured search provider.
4. Collect and rank candidate sources.
5. Fetch and clean the text of selected pages.
6. Extract factual claims with supporting text and source URLs.
7. Detect missing evidence or conflicting sources.
8. Generate a short Markdown report with numbered, clickable citations.
9. View the report and its sources in a custom React and TypeScript interface backed by a FastAPI API.
10. Save the report locally as a Markdown file.

## Explicit boundaries

The first version will not:

- provide professional medical, legal, or financial advice;
- guarantee that every web source is correct;
- crawl the entire internet;
- bypass paywalls, login barriers, or access controls;
- publish reports automatically;
- deploy to a cloud platform;
- store user secrets in the repository;
- make unsupported claims when evidence is unavailable.

Deployment is intentionally deferred until the local application, tests, evaluation, security review, and documentation are complete.

## Core workflow

```text
Question
  -> Query planning
  -> Web search
  -> Source ranking
  -> Page fetching
  -> Text cleaning
  -> Evidence extraction
  -> Evidence validation
  -> Report generation
  -> Citation display and Markdown export
```

## Success criteria

The project will be considered successful when:

- a user can complete the full workflow from the custom React interface backed by FastAPI;
- every important report claim has a source URL or is clearly marked as uncertain;
- citations point to the correct source;
- source disagreement is surfaced instead of silently hidden;
- duplicate and unusable pages are filtered out;
- failed searches and failed page fetches produce understandable messages;
- reports can be saved and reopened as Markdown files;
- repeated searches can use caching to reduce unnecessary API calls;
- the project has automated tests for the main processing components;
- evaluation results are recorded for a representative question set;
- no API keys or private credentials are committed to Git.

## Initial quality targets

These targets will be measured during evaluation and may be refined after we have test data:

| Metric | Initial target |
| --- | --- |
| Citation coverage for important claims | At least 95% |
| Unsupported important claims | 0 in the final report |
| Citation-to-source correctness | At least 95% |
| Duplicate source rate | Below 10% |
| Successful handling of ordinary research questions | At least 90% of test runs |
| Local report generation | Completed within a practical few minutes |

## Expected output

Each completed research run should produce:

- the original research question;
- a concise report with headings and numbered citations;
- a source list containing title, URL, and useful metadata;
- an evidence record used to construct the report;
- warnings when evidence is weak, missing, or contradictory;
- timing and cost information where the configured providers make it available.

## Definition of done for the whole project

The project is ready for a later deployment phase only after the local MVP works end to end, tests pass, evaluation results are documented, security boundaries are reviewed, the README is complete, and the application has been demonstrated with several different research topics.
