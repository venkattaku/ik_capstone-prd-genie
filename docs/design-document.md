# PRD Genie – Design Document

Nov 22, 2026 (revised Nov 25, 2026) · Venkata Martha

## Overview

PRD Genie is one n8n workflow: input is extracted, checked against the source, reviewed by a PM/TPM, then turned into a PRD and stories while a gap analysis runs in parallel.

![PRD Genie architecture](architecture.png)

The run stops early when nothing extractable remains or the reviewer rejects, and every run is logged as one Langfuse trace with scores.

## Orchestration pattern

PRD Genie uses a sequential pipeline: every input goes through the same stages in the same order (extract, review, generate PRD, break into stories), because each stage needs the validated output of the one before it.

- **Why not a router:** inputs differ in quality, not in kind. One extractor prompt handles transcripts, briefs and notes, so there is no separate parser per input type to route to.
- **Why not hierarchical:** inputs are a single document, so there is no multi-document decomposition to manage.
- **One parallel branch:** the Gap Analyzer reads the approved extraction at the same time as the PRD Generator. It does not need the PRD, so it adds no latency.
- **Early exit:** if the extractor finds no extractable requirements (T2, T5, T9), the run stops and returns what is missing instead of generating a PRD.

## Agents

Four LLM agents, each with one job and a fixed JSON output, plus two code checks that need no LLM.

| Agent | Input | Output | Key rule |
| --- | --- | --- | --- |
| Requirement Extractor | Raw transcript, brief or notes | Items typed requirement, constraint, stakeholder, deadline, dependency or NFR; each labelled stated, ambiguous or assumption, with a source quote | Never add anything not in the text; copy numbers and acceptance criteria verbatim |
| Grounding check (code) | Extractor JSON plus source text | Items whose quote is not found in the source, or whose numbers do not appear in it | Ungrounded items are dropped and logged as hallucinations |
| PRD Generator | Approved requirements plus the PRD template | PRD with every template section filled | Uses only approved items; empty fields say "Not specified in source"; stakeholders only from stakeholder items |
| Story Breakdown | PRD | Epics, features and "As a [user]" stories with Must/Should/Nice priority | Criteria are carried over verbatim; one story set per persona |
| Gap Analyzer (extended) | Approved requirements | Missing information, contradictions, dependency risks, clarification questions | Flags contradictions and tensions the source wording supports, without choosing a side; no generic best-practice gaps |

## Prompting and data grounding

Grounding is enforced twice: in the prompts, and in code that does not trust the model.

- **Three labels:** the extractor must tag each item *stated* (said in the text), *ambiguous* (said but unclear or conflicting) or *assumption* (not said). Assumptions are never promoted into the PRD.
- **Quote or drop:** every item carries a verbatim source quote. A code node checks that the quote exists in the input and that every number in the item appears in the source. Failures are removed and counted.
- **Context only from the input:** prompts tell the model to ignore general knowledge about the domain, and give it no other documents to draw on.
- **Say "insufficient":** the prompts define an explicit insufficient-input outcome, so vague, empty or incomplete input (T2, T5, T9) returns a list of what is missing, not a guess.
- **Low temperature and structured output:** temperature 0 and JSON output mode on the extractor, story and gap agents keep results repeatable and checkable.

## Human-in-the-loop

A PM/TPM reviews the extracted requirements before any PRD is generated. The workflow pauses after the grounding check and shows the reviewer each item with its label and source quote. The reviewer chooses Approve or Reject and can paste an edited items list to replace the extracted one. Only approved items continue. Review edits are logged, which gives a direct measure of extraction quality. A "Skip review" dropdown on the input form skips the pause, so the baseline tests ran unattended; an edit is logged as review_edited.

## Tool rationale

The stack stays low-code so the workflow can be exported as JSON and read by non-engineers. OpenAI and Langfuse (US cloud) are the chosen LLM and tracing tools.

| Need | Choice | Why |
| --- | --- | --- |
| Workflow platform | n8n Cloud | Required by the build; visual canvas and a Form node for the review step. The 12 baseline cases were run through the form trigger |
| LLM | OpenAI Chat Completions (gpt-4o-mini), called from one HTTP Request node per agent; the model name and all prompts live in one Config node | JSON output mode for repeatable results, and token usage returned on every call for cost tracking |
| Document ingestion | n8n form trigger accepting pasted text | Covers transcripts, briefs and notes with one entry point |
| Grounding check | n8n Code node | Deterministic string and number matching; no LLM judging its own output |
| Review step | n8n Form node (a second form page) | Pauses the run until the PM/TPM approves |
| Observability | Langfuse US cloud, called from HTTP Request nodes: OTLP/JSON traces plus the scores API (LangWatch is an alternative) | One trace per run, one generation per agent, numeric scores per run (hallucination flags, tokens, stopped) |
| Output | Markdown PRD and stories, optionally written to Google Docs or Notion | Matches the assignment's export options |
| Authentication | n8n credentials store and API keys; webhook header auth | Secrets stay out of the workflow JSON |

## Evaluation, observability and cost

Every change to a prompt or model is judged by rerunning the 12 baseline cases (T1–T12) and checking the outputs against the expected-keyword and must-not rules.

- **Pass or fail per case:** keyword checks for required items (for example the 2-second load time and Q3 deadline in T1), and must-not checks for invented requirements, altered numbers (T7) and a PRD built from nothing (T9).
- **Hallucination tracking:** each run records removed_items, ungrounded_criteria and ungrounded_numbers, summed as hallucination_flags and logged as Langfuse scores. A rising count on a fixed dataset signals a prompt or model regression.
- **Traces:** each run is one OTel trace with a generation per agent, holding input, output and token usage.
- **Cost:** token usage is recorded on every generation and summed as total_tokens, so cost per PRD can be read from the traces. One chat model for all agents keeps cost tracking simple; a cheaper model for the Gap Analyzer is an option once quality is measured.
- **Cost controls:** the extractor runs once per input and the grounding check is code, so it adds no model cost. A per-run token cap for long transcripts is not built yet. The final baseline runs used about 3,400–3,800 tokens per case that produced a PRD.

## As built: results and changes after testing

The workflow passed 8 of the 12 baseline cases and 4 were partial (T2, T4, T5, T6); the model is OpenAI gpt-4o-mini. Per-case outputs and execution ids are in [baseline-results.md](baseline-results.md).

- **Conflicts:** the extractor must compare every pair of items and report conflicts without stopping the run (T3 first stopped or missed the conflict).
- **Template:** the PRD Generator follows the supplied `prd_template.md` section by section (needed for T11).
- **Prompt leak:** an example inside the PRD prompt ("PM: Sarah") appeared in other PRDs as an invented stakeholder. The grounding metrics reported 0 flags because the text had no numbers. The example was removed and all cases re-run.
- **Speculative gaps:** the Gap Analyzer first invented tensions (six for T8); it now reports only what the source wording supports.

### Known gaps

- The grounding check does not verify names or free text the PRD writer adds. Next step: check every name and role in the PRD against the approved items.
- Missing-information questions and Must/Should priorities vary from run to run.
- Stories for single requirements are sometimes ungrammatical, and T6 loses who wanted what.
- The workflow was tested in n8n test mode and is not activated for production.
