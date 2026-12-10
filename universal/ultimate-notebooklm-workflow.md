---
name: ultimate-notebooklm-workflow
description: "Use NotebookLM for source-grounded Q&A, studio artifacts and research import. Use when the user asks for NotebookLM work and the NotebookLM tools or the `nlm` CLI are available."
argument-hint: "[notebook | source-query | studio-artifact | research]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# NotebookLM

First check authentication. On an auth failure run `nlm login` (via the shell), then retry once. If it still fails, stop and report; use `save_auth_tokens` only as a fallback. Keep cookies and tokens out of logs, sources and repo files.

NotebookLM is a cloud destination. Reading local files does not authorize uploading them, creating notebooks, adding sources or sharing output. Exclude credentials and private customer data from sources.

## Depth

Quick (default): one query against an existing notebook. Full: create a notebook, ingest sources, generate artifacts or import research.

## Workflows

1. **Create notebook and add sources.** `notebook_list` to check for an existing match first; `notebook_create` only when authorized. `source_add` with `source_type` url, text, drive or file. Record notebook and source IDs immediately; do not re-add a source already listed.
2. **Ask a grounded question.** `notebook_query` with the notebook ID. Check that material claims map to a source and quote or paraphrase correctly. For a missing answer, report the gap; do not add sources silently.
3. **Create a studio artifact.** `studio_create` with `artifact_type` (audio, video and others as exposed), then poll `studio_status` with a bounded wait until complete. A started job is not a finished artifact.
4. **Research and import.** `research_start`, poll `research_status`, then `research_import` only the reviewed results the user authorized. Keep external findings distinct from notebook sources.
5. **Download an artifact.** `download_artifact` with `artifact_type` once `studio_status` shows it complete. Report the real saved path.

## Verify

Confirm each step from the tool's returned state (source listed, job complete, file exists). On a timeout, resume the same job ID instead of repeating the action. A mock does not prove a live account.

## Stop

Ask before uploading local or sensitive files, creating or deleting notebooks, sharing, or importing research into a corpus. Done when the answer or artifact is returned with source provenance and any gaps.

## Handoffs

[ultimate-research-workflow](../ultimate-research-workflow/SKILL.md) for wider web research; [ultimate-document-workflow](../ultimate-document-workflow/SKILL.md) for extracting text from documents before upload; [ultimate-project-workflow](../ultimate-project-workflow/SKILL.md) for orchestration.
