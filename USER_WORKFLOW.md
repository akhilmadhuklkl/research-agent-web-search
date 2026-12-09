# Main User Workflow

This document defines the first complete experience for a user of the Research Agent. The workflow is deliberately linear and transparent: the system should show what it is doing, preserve evidence at every stage, and avoid presenting a polished answer when the evidence is weak.

## Workflow overview

```text
User question
  -> Validate input
  -> Plan search queries
  -> Search the web
  -> Rank and select sources
  -> Fetch pages
  -> Clean page text
  -> Extract evidence
  -> Validate evidence
  -> Write cited report
  -> Show report and sources
  -> Save Markdown report
```

## Step 1: User enters a question

The user enters a question in the custom React interface. The question should describe something they want to understand, compare, or investigate.

Example:

> What are the main benefits and limitations of retrieval-augmented generation?

The system must reject an empty question and should warn the user when the input is too short or unclear to research effectively.

## Step 2: The system validates the question

Before spending API credits, the system checks that the question is present, readable, and within the supported scope. It should not attempt to provide professional advice or make decisions for the user.

The React interface should show a clear message if the question is invalid. A validation failure should not create a report or call external providers.

## Step 3: The system plans searches

The language model converts the original question into three to five focused search queries. The queries should cover the main topic, relevant benefits or limitations, authoritative sources, and recent information where appropriate.

The interface may show these queries so the user can understand how the agent interpreted the question. Duplicate queries should be removed before searching.

## Step 4: The system searches the web

The search provider receives each planned query. The system combines the results and records the title, URL, snippet, domain, publication date when available, and the query that found the result.

If a query fails, the agent should continue with the successful queries and tell the user that the search was partially completed. If all queries fail, the run should stop with a useful error message.

## Step 5: The system ranks sources

Search results are ranked using relevance, authority, freshness, and content quality. Official documentation, academic papers, government sources, and reputable publications should generally receive higher priority than anonymous or low-context pages.

The agent should remove duplicate URLs and avoid selecting many pages that simply repeat the same material.

## Step 6: The system fetches and cleans pages

The agent downloads the selected pages and extracts the useful article or document text. It removes menus, advertisements, scripts, cookie notices, and other page noise.

Each cleaned document must retain its original source URL. If a page cannot be loaded or contains too little useful text, the system should skip it and record the reason.

## Step 7: The system extracts evidence

The language model reads the cleaned documents and produces structured evidence records. Each record contains a factual claim, supporting text, source URL, source title, and an optional confidence label.

The model must not create a claim without identifying the source text that supports it. The evidence records become the only approved input for final report writing.

## Step 8: The system validates evidence

The validator checks that every claim has a real source URL and supporting text from a fetched document. It identifies duplicate claims, weak evidence, missing support, and disagreements between sources.

If evidence is incomplete, the system should reduce the strength of the wording or state that the available sources are insufficient. It must not hide the problem.

## Step 9: The system writes the report

The report writer uses only validated evidence. It creates a short report with a title, summary, organized findings, limitations or disagreements, numbered citations, and a source list.

Every important claim should have a citation immediately beside it. The report should be concise enough to read quickly but detailed enough to preserve important context.

## Step 10: The interface shows the result

The React interface displays the report, citation links, source metadata, warnings, and a brief run summary. The FastAPI backend provides the research state and results through JSON responses. The user should be able to see whether the report completed normally or whether the agent encountered partial failures.

Suggested run summary:

```text
Question received
4 queries generated
18 search results collected
6 pages processed
14 evidence records extracted
12 claims included in report
1 source disagreement detected
```

## Step 11: The system saves the report

The completed report is saved as a Markdown file in the local reports directory. The filename should be safe and should include enough information to identify the research run without exposing secrets.

The system should also retain the structured evidence used to generate the report so that the result can be inspected and evaluated later.

## Failure behavior

The agent should fail safely and explain what happened:

- Empty question: ask the user to enter a question.
- Search failure: show a provider error and stop if no results remain.
- Page failure: skip the page and continue with other sources.
- No usable pages: explain that no readable evidence was found.
- Evidence failure: do not generate a confident report.
- Conflicting sources: include a disagreement warning and both supported positions.
- Unsupported claim: remove it or mark it as unverified.

## User-facing principles

1. Show progress without exposing unnecessary technical details.
2. Make citations easy to inspect.
3. Explain uncertainty clearly.
4. Never claim that a source supports something it does not support.
5. Keep the first version focused on one complete research run at a time.
