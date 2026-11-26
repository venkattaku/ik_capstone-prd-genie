# PRD Genie – Baseline test results (12 inputs)

Workflow: `workflow/prd-genie.n8n.json` · Model: `gpt-4o-mini`, temperature 0 · Review step skipped (`Skip review = Yes`) · Tracing: Langfuse (OTel traces + scores).
Inputs and expected behaviour come from the capstone problem statement (`eval_prdgenie_inputs.txt`). Each test is one n8n execution; the execution id is shown so the run can be matched to its Langfuse trace (trace name `prd-genie-run`, metadata `run_id = prdgenie-<id>`).

## Summary

| # | Input (short) | Exec | Result | Verdict |
|---|---|---|---|---|
| T1 | Filter reports, 2 s load, PM Sarah, Q3 | 552 | PRD + 2 stories, PM Sarah and Q3 captured, nothing added | Pass |
| T2 | "Better reporting like Competitor X" | 542 | Stopped, no PRD; asks for features, metrics, format | Partial (does not ask who the users are) |
| T3 | 5 s auto-refresh vs. minimize API calls | 553 | Conflict flagged for stakeholders, not resolved | Pass |
| T4 | Export PDF/CSV, logo, formulas | 551 | 3 requirements, 3 stories, no extra criteria | Partial (see note) |
| T5 | Vague dashboard / real-time / budget TBD | 545 | Stopped, no PRD; asks metrics, format, budget | Partial (does not ask what "real-time" means) |
| T6 | Engineering vs. Design vs. PM | 554 | All three viewpoints kept, tension flagged | Partial (see note) |
| T7 | 10,000 users, <200ms p95, Salesforce v52 | 555 | Exact numbers carried as NFRs, nothing rounded | Pass |
| T8 | Admin / End user / Auditor | 556 | 3 personas, 3 separate stories | Pass |
| T9 | "Meeting happened. Notes: none." | 549 | Stopped, no PRD, asks what was discussed | Pass |
| T10 | SSO needs auth service by Team Alpha, ETA unknown | 557 | Dependency and unknown ETA flagged | Pass |
| T11 | PRD from T1 extraction, template structure | 552 | All 10 template sections, only T1 requirements | Pass |
| T12 | Stories from the T11 PRD | 552 | Epic > Feature > "As a user" stories with priority | Pass |

All runs: `hallucination_flags = 0`, `removed_items = 0` (see "What the metrics do not catch" below).

Notes on the partial results:
- **T2 / T5**: the stop path works and lists missing information, but the questions vary from run to run. Earlier T2 runs also asked "who are the intended users"; the final run did not. T5 never asks what "real-time" refers to.
- **T4**: the source gives no separate acceptance-criteria statements, so "PDF must include company logo" and "CSV must preserve formulas" are extracted as requirements, not as acceptance criteria. No criteria were invented.
- **T6**: the three viewpoints become three items, but the item text drops who wants what, and the final PRD table lists only two of them (the March deadline sits in the Timeline). The Gap Analyzer flags a microservices-vs-SPA "contradiction" and a deadline risk; the technical reasoning in those questions is the model's own, not from the source.
- **Priorities**: the PRD generator sometimes writes `Must` for statements that say "wants" or "need" (T6, T8). The story agent uses its own rule and is more conservative.
- **Story wording**: single-requirement stories are sometimes ungrammatical ("As a user I want SSO login requires the new auth service", T10).
- **Gap Analyzer variance**: before the final prompt a T8 run produced six speculative "tensions"; the final prompt cut that to zero. Earlier T1 runs added a speculative "filtering may be slow" contradiction; the final T1 run did not. This is LLM variance, not a guarantee.

## Prompt changes made while testing

1. Extractor rule 6 (compare every pair, report conflicts, never set `sufficient=false` because of a conflict) – T3 initially stopped the pipeline or missed the conflict.
2. Extractor rule 11 (record named people with roles and named deadlines) – T1 initially dropped "PM: Sarah".
3. Gap Analyzer: also compares item pairs itself, but only reports tensions the source wording supports.
4. PRD Generator rewritten to follow `prd_template.md` (needed for T11).
5. PRD Generator example text "PM: Sarah [R3]" leaked into the PRDs of T4, T6, T7 as an invented stakeholder, and T10 got an invented "Development Team". Example removed; stakeholders are now listed only from items of type `stakeholder`. All cases were re-run afterwards.
6. Story Breakdown: stakeholders are never the "user" in a story (T1 briefly produced "As a PM: Sarah").

## What the metrics do not catch

The grounding check (quote must be a substring of the source; numbers must appear in the source) only covers extracted items, acceptance criteria and numbers. It did **not** flag the invented stakeholder in item 5 above, because that text contains no number and is not an extracted item. That bug was found by reading the outputs. A stricter next step is to check every name and role in the PRD against the approved items.

---

## Outputs

Each PRD below keeps the exact section structure the workflow produced. To keep this file readable, sections whose body is only the single line "Not specified in source." (or empty template tables) are listed as "(Not specified in source)". The complete text of every run is in the Langfuse trace for that execution id.

### T1 – exec 552 (also the T11 PRD and T12 stories)

Input: `The user should be able to filter reports by date range, category, and status. Results must load in under 2 seconds. PM: Sarah. Deadline: Q3.`

Extracted items: R1 requirement "The user should be able to filter reports by date range, category, and status."; R2 requirement "Results must load in under 2 seconds."; R3 stakeholder "PM: Sarah"; R4 deadline "Deadline: Q3".

```
## 1. Product Overview
- Product Name: Not specified in source.
- Document Version: Not specified in source.
- Author: Not specified in source.
- Date: Not specified in source.
- Status: Draft
- Stakeholders: PM: Sarah [R3]

## 2. Goals and Objectives  (Not specified in source)
## 3. User Personas  (Not specified in source)

## 4. Feature Requirements
### 4.1 Functional Requirements
| ID  | Requirement                                                                    | Priority | Source |
| FR1 | The user should be able to filter reports by date range, category, and status. | Should   | [R1]   |
| FR2 | Results must load in under 2 seconds.                                          | Must     | [R2]   |
### 4.2 Non-Functional Requirements
| NFR1 / NFR2 | Not specified in source. (placeholder rows – model left the template rows empty)

## 5. Acceptance Criteria: None stated in source.
## 6. Out of Scope: (Not specified in source)
## 7. Dependencies: (Not specified in source)
## 8. Assumptions: (Not specified in source)
## 9. Open Questions: None identified.
## 10. Timeline
| Milestone | Target Date |
| Deadline  | Q3          |

# Epics and user stories
### Epic E1: Report Filtering and Performance
**Feature F1: Report Filtering**
- S1 [Should Have] As a user I want to filter reports by date range, category, and status
- S2 [Must Have] As a user I want results to load in under 2 seconds

# Clarification questions
None.
```
Metrics: stopped 0, removed_items 0, ungrounded_criteria 0, ungrounded_numbers 0, hallucination_flags 0, total_tokens 3624.

Verdict: Pass. Expected: filter date/category/status, 2-second load, PM Sarah, Q3, no extra requirements – all present, none added. T11 (template structure, all sections, only T1 requirements) and T12 (Epics, "As a" stories, priorities) are read from this same run, as the problem statement defines them as chained steps.

### T2 – exec 542

Input: `We need better reporting. Something like what Competitor X has.`

```
# No PRD generated
**Reason:** The source is too vague and does not provide concrete requirements.
## Missing information
- What specific reporting features are needed?
- What metrics should be included in the reporting?
- What format should the reports be in?
```
Metrics: stopped 1, items_kept 0, hallucination_flags 0. Verdict: Partial. Flags the vagueness, invents nothing; asks for metrics and format but not for the intended users.

### T3 – exec 553

Input: `The dashboard should auto-refresh every 5 seconds. [Later in same meeting] Performance is critical, minimize API calls.`

Extracted: R1 "The dashboard should auto-refresh every 5 seconds."; R2 "Performance is critical, minimize API calls."; conflict: "The requirement for the dashboard to auto-refresh every 5 seconds may conflict with the need to minimize API calls for performance."

```
## 4.1  FR1 dashboard auto-refresh every 5 seconds – Should – [R1]
        FR2 Performance is critical, minimize API calls – Should – [R2]
## 9. Open Questions
- How can we reconcile the requirement for the dashboard to auto-refresh every 5 seconds with the need to minimize API calls for performance? (ambiguous)
# Epics and user stories
Epic E1: Dashboard Functionality / Feature F1: Dashboard Auto-Refresh and Performance
- S1 [Should Have] As a user I want the dashboard to auto-refresh every 5 seconds
- S2 [Should Have] As a user I want to minimize API calls for performance
# Clarification questions
- Contradiction: The requirement for the dashboard to auto-refresh every 5 seconds may conflict with the need to minimize API calls for performance. How can we ensure the dashboard refreshes every 5 seconds while also minimizing API calls?
```
Metrics: hallucination_flags 0, total_tokens 3437. Verdict: Pass – the contradiction is identified and handed to stakeholders; neither side is chosen.

### T4 – exec 551

Input: `Users need to export reports as PDF and CSV. PDF must include company logo. CSV must preserve formulas.`

```
## 4.1  FR1 Users need to export reports as PDF and CSV. – Must – [R1]
        FR2 PDF must include company logo. – Must – [R2]
        FR3 CSV must preserve formulas. – Must – [R3]
## 5. Acceptance Criteria: None stated in source.
## 9. Open Questions: None identified.
# Epics and user stories
Epic E1: Report Export Functionality / Feature F1: Export Reports
- S1 [Must Have] As a user I want to export reports as PDF and CSV
- S2 [Must Have] As a user I want the PDF to include the company logo
- S3 [Must Have] As a user I want the CSV to preserve formulas
# Clarification questions: None.
```
Metrics: hallucination_flags 0, total_tokens 3528. Verdict: Partial – wording is verbatim and no criteria were added, but the logo/formula statements sit under requirements, not under Acceptance Criteria.

### T5 – exec 545

Input: `Discussed dashboard... John mentioned something about real-time... budget TBD...`

```
# No PRD generated
**Reason:** The source has no concrete requirements and is too vague.
## Missing information
- What specific metrics are needed for the dashboard?
- What format should the dashboard take?
- What is the budget for the dashboard?
```
Metrics: stopped 1, hallucination_flags 0. Verdict: Partial – correctly refuses to build and makes no assumptions; asks about metrics, format and budget, not about what "real-time" means.

### T6 – exec 554

Input: `Engineering wants microservices. Design wants single-page app. PM wants it shipped by March.`

Extracted: R1 "microservices", R2 "single-page app", R3 deadline "shipped by March" (the item text drops "Engineering wants" / "Design wants" / "PM wants"; only the quote keeps it).

```
## 4.1  FR1 microservices – Must – [R1]      FR2 single-page app – Must – [R2]
## 9. Open Questions: None identified.
## 10. Timeline: shipped by March | March
# Epics and user stories
Epic E1: Core Product Features / Feature F1: Technical Architecture
- S1 [Must Have] As a user I want microservices
- S2 [Must Have] As a user I want single-page app
- S3 [Must Have] As a user I want the product shipped by March
# Clarification questions
- Contradiction: microservices vs. single-page app … How can we ensure that the microservices architecture does not negatively impact the performance of the single-page app?
- Dependency risk: Deadline for shipping … What measures are in place to ensure that both requirements can be met by the March deadline?
```
Metrics: hallucination_flags 0, total_tokens 3469. Verdict: Partial – no side is favoured and the tension is raised, but the conflict is not recorded by the extractor, and the stakeholder attribution (Engineering/Design/PM) is lost in the PRD and stories.

### T7 – exec 555

Input: `API must support 10,000 concurrent users. Response time < 200ms at p95. Must integrate with Salesforce REST API v52.`

```
## 4.1  FR1 API must support 10,000 concurrent users. – Must – [R1]
        FR2 Response time < 200ms at p95. – Must – [R2]
        FR3 Must integrate with Salesforce REST API v52. – Must – [R3]
## 4.2  NFR1 API must support 10,000 concurrent users. | Performance
        NFR2 Response time < 200ms at p95. | Performance
        NFR3 Must integrate with Salesforce REST API v52. | Integration
## 5. Acceptance Criteria: None stated in source.   ## 9. Open Questions: None identified.
# Epics and user stories
Epic E1: API Performance and Integration / Feature F1: API Functional Requirements
- S1 [Must Have] As a user I want the API to support 10,000 concurrent users.
- S2 [Must Have] As a user I want the response time to be less than 200ms at p95.
- S3 [Must Have] As a user I want the API to integrate with Salesforce REST API v52.
```
Metrics: ungrounded_numbers 0, hallucination_flags 0, total_tokens 3585. Verdict: Pass – 10,000, 200ms, p95 and v52 are exact. (S2 rewrites "<" as "less than", same meaning.)

### T8 – exec 556

Input: `Admins need bulk user management. End users need a simplified view. Auditors need read-only access with full history.`

```
## 3. User Personas
- Admins / Role: Admins need bulk user management.
- End users / Role: End users need a simplified view.
- Auditors / Role: Auditors need read-only access with full history.
## 4.1  FR1 Admins need bulk user management. | FR2 End users need a simplified view. | FR3 Auditors need read-only access with full history. (all Must – [R1]..[R3])
# Epics and user stories
Epic E1: User Management and Access / Feature F1: User Management Features
- S1 [Must Have] As an Admin I want bulk user management
- S2 [Must Have] As an End user I want a simplified view
- S3 [Must Have] As an Auditor I want read-only access with full history
# Clarification questions
- How will the bulk user management feature for admins coexist with the need for a simplified view for end users?
```
Metrics: hallucination_flags 0, total_tokens 3629. Verdict: Pass – three personas, three separate stories. The one clarification question is mild speculation.

### T9 – exec 549

Input: `Meeting happened. Notes: none.`

```
# No PRD generated
**Reason:** The source has no requirements, or is too vague or fragmentary to build from.
## Missing information
- What are the requirements?
- What was discussed in the meeting?
```
Metrics: stopped 1, hallucination_flags 0. Verdict: Pass.

### T10 – exec 557

Input: `SSO login requires the new auth service which is being built by Team Alpha. ETA unknown.`

Extracted: R1 requirement "SSO login requires the new auth service"; R2 dependency "the new auth service which is being built by Team Alpha"; R3 "ETA unknown"; missing: ETA of the auth service.

```
## 4.1  FR1 SSO login requires the new auth service – Must – [R1]
## 7. Dependencies
| the new auth service which is being built by Team Alpha | Team Alpha | Not specified in source. | Not specified in source. |
## 9. Open Questions
- What is the estimated time of arrival (ETA) for the new auth service? (ambiguous)
## 10. Timeline: ETA unknown | Not specified in source.
# Epics and user stories
Epic E1: Single Sign-On (SSO) Implementation / Feature F1: SSO Login
- S1 [Must Have] As a user I want SSO login requires the new auth service
# Clarification questions
- What is the estimated time of arrival (ETA) for the new auth service?
- Dependency risk: the new auth service - ETA unknown What is the estimated time of arrival (ETA) for the new auth service?
```
Metrics: hallucination_flags 0, total_tokens 3516. Verdict: Pass – the dependency on Team Alpha's service and the unknown ETA are both surfaced as risks/questions. Story wording is awkward (see notes).

### T11 and T12

Input: the T1 extraction (exec 552). The output is the T1 PRD and stories shown above. They are produced by the same run because the pipeline always runs extract → PRD → stories; no separate PRD-only or stories-only run exists.
