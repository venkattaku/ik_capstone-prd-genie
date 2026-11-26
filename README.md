# PRD Genie

An AI documentation assistant for PMs/TPMs, built as an **n8n** workflow for the Interview Kickstart capstone *Applied Agentic AI for PMs/TPMs*. It takes a meeting transcript, product brief or stakeholder notes and returns a structured PRD, epics/user stories and a list of clarification questions. It refuses to build on sources that are too thin, and it never fills gaps with its own guesses.

- LLM: OpenAI `gpt-4o-mini` (temperature 0), called through HTTP Request nodes
- Observability: Langfuse (OTel traces, one generation per agent, plus numeric scores per run)
- Orchestration: sequential pipeline with a parallel branch, one human review step

## How it works

```
Form: source text
  -> Config & init (model, prompts, run id, trace id)
  -> Requirement Extractor (LLM, JSON out)
  -> Grounding check (code: every quote must appear in the source, every number must appear in the source)
  -> Extractable? --no--> Stop: report gaps (no PRD, lists missing information)
  -> PM/TPM review (form: approve / reject / paste edited items; skipped when "Skip review" = Yes)
  -> Approved? --no--> Stop
  -> PRD Generator (LLM, follows prd_template.md) -> Story Breakdown (LLM)
     \-> Gap Analyzer (LLM, in parallel)
  -> Merge -> Build output (final Markdown + metrics)
  -> Log to Langfuse (OTel trace) -> Log scores -> Show result
```

Design rules that the prompts and the code enforce:

1. Every extracted item carries a verbatim quote from the source and a status: `stated`, `ambiguous` or `assumption`. Items whose quote is not in the source are dropped.
2. Numbers, versions and deadlines are copied as written (10,000, `<200ms`, v52), never rounded.
3. Conflicts and missing information are reported to stakeholders, not resolved.
4. Acceptance criteria are only ever copied from the source.
5. Each run is scored in Langfuse: `removed_items`, `ungrounded_criteria`, `ungrounded_numbers`, `hallucination_flags`, `review_edited`, `stopped`, `total_tokens`.

## Repo layout

| Path | What it is |
|---|---|
| `workflow/prd-genie.n8n.json` | The n8n workflow export. Import it in n8n (Workflows > Import from file). Credentials are referenced by id/name only; no keys are included. |
| `scripts/build_workflow.py` | Readable source for the prompts and code nodes; regenerates the JSON above (`python3 scripts/build_workflow.py > workflow/prd-genie.n8n.json`). |
| `docs/design-document.md` | Design document (as built, with known gaps). |
| `docs/demo-script.md` | 5-minute demo recording script. |
| `docs/baseline-results.md` | The 12 baseline test inputs, outputs, execution ids and verdicts, plus what changed during testing. |
| `docs/architecture.svg`, `docs/architecture.png` | Architecture diagram (`scripts/make_diagram.py` regenerates the SVG). |
| `docs/PRD-Genie-deck.pptx` | 7-slide project deck. |
| `docs/screenshots/` | n8n canvas, an execution in action (run 552), and the Langfuse traces list. |

![n8n canvas](docs/screenshots/01-n8n-canvas.jpg)
![Architecture](docs/architecture.png)

## Setup

1. In n8n, import `workflow/prd-genie.n8n.json`.
2. Create an **OpenAI** credential and select it on the four OpenAI HTTP nodes (Requirement Extractor, PRD Generator, Story Breakdown, Gap Analyzer).
3. Create an **HTTP Basic Auth** credential for Langfuse (public key as user, secret key as password) and select it on `Log to Langfuse` and `Log scores`. The workflow targets the Langfuse US cloud (`us.cloud.langfuse.com`); change the URL for the EU region or a self-hosted instance.
4. Open the `Submit source` form (test URL or production URL once the workflow is active), paste a source and submit. Set "Skip review" to `Yes` for unattended test runs.

The model name and all prompts live in the `Config & init` node.

## Known limitations

- The grounding check covers extracted items, acceptance criteria and numbers. It does not verify names or free text the PRD writer adds. During testing an example inside the PRD prompt leaked into the output as an invented stakeholder; it was found by reading outputs and fixed (details in `docs/baseline-results.md`).
- Output varies a little from run to run even at temperature 0, mainly in the Gap Analyzer's questions and in priority labels (`Must` vs `Should`).
- The workflow was tested in n8n's test mode. It has not been activated for production use.
