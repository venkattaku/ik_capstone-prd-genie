# PRD Genie – 5-minute demo script

Target length 5:00. Record the screen at 1080p with your mic on; a browser window at 100% zoom with two tabs: **n8n** (workflow `PRD Genie`, canvas visible) and **Langfuse** (Tracing page). Speak in first person; the lines in quotes are suggested, put them in your own words.

## Before you hit record (2 minutes)

1. n8n: open the workflow, click **Execute workflow** so the form is listening (test mode only listens for one submission, so repeat this before each live run). Keep the test form URL ready in a third tab.
2. Open the three inputs in a text file so you can paste them quickly:
   - **T1:** `The user should be able to filter reports by date range, category, and status. Results must load in under 2 seconds. PM: Sarah. Deadline: Q3.`
   - **T3:** `The dashboard should auto-refresh every 5 seconds. [Later in same meeting] Performance is critical, minimize API calls.`
   - **T9:** `Meeting happened. Notes: none.`
3. Langfuse: filter Tracing to the last hour, and confirm OpenAI and Langfuse credentials still work by running T9 once (it is the cheapest run).
4. Close the n8n migration banner and collapse the sidebar so the canvas is large.

## Timeline

| Time | On screen | Say |
| --- | --- | --- |
| 0:00–0:30 | Slide 1 or the README | "PMs spend hours turning meeting notes into PRDs and stories, and a plain LLM fills the gaps with requirements nobody asked for. PRD Genie is an n8n workflow that produces the PRD, stories and open questions, and refuses to invent." |
| 0:30–1:15 | n8n canvas, left to right | "Input comes in through a form. A Config node holds the model and prompts. The Requirement Extractor returns items, each with a verbatim quote. A code node, not an LLM, drops any item whose quote or numbers are not in the source. If nothing is left, the run stops here. Otherwise a PM reviews, then the PRD Generator and Story Breakdown run, with the Gap Analyzer in parallel. Everything is traced in Langfuse." |
| 1:15–2:30 | **Live run, T1** (Skip review = **No**) | Paste T1, submit. "Here is the review step: every item with its label and its source quote." Point at `PM: Sarah` and `Deadline: Q3`. Choose **Approve**. When the result appears: "The PRD follows our template. Notice the 2-second load time and Q3 are exactly as written, the PM is Sarah, and nothing else was added: empty sections say 'Not specified in source'." Scroll to the stories. |
| 2:30–3:15 | **Live run, T3** (Skip review = **Yes**) | Paste T3, submit. "Two statements pull against each other. PRD Genie does not pick a winner; it flags the contradiction as a question for stakeholders." Show the Clarification questions section. |
| 3:15–3:45 | **Live run, T9** (Skip review = Yes) | "With no notes at all, it produces no PRD and lists what is missing." Show the "No PRD generated" output. |
| 3:45–4:30 | Langfuse Tracing | Open the T1 trace. "One trace per run, a generation per agent with input, output and tokens. Scores on each run: hallucination flags, removed items, total tokens." Open the Scores or trace metadata for the same run. |
| 4:30–5:00 | `docs/baseline-results.md` or the results slide | "I ran all 12 baseline inputs: 8 pass, 4 partial. The partials are mostly question wording and priorities that vary between runs. One real bug I found by reading outputs: an example in my prompt leaked into PRDs as an invented stakeholder, and the metrics did not catch it. Next I would check every name in the PRD against the approved items." |

## Tips

- Each live run takes about 20–40 seconds. Talk through the canvas while it runs, or cut the wait in editing.
- If a live run fails (a credential, a timeout), switch to the saved execution: n8n **Executions** tab, runs 552 (T1), 553 (T3), 549 (T9), and keep narrating.
- Do not show the credential pages; the Langfuse and OpenAI keys are visible there.
- Stay under 5:00: if you are running long, drop the T9 run and just describe it.
