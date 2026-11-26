#!/usr/bin/env python3
"""Rebuilds workflow/prd-genie.n8n.json from readable sources.

The n8n export is one big JSON file with code and prompts escaped inside strings.
This script keeps those pieces readable (prompts in this file, JS in the
constants below) and emits the exact JSON that n8n imports.

Usage: python3 scripts/build_workflow.py > workflow/prd-genie.n8n.json
"""
import json

J = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)

# ---------------------------------------------------------------- prompts
PROMPTS = {
    "extractor": "\n".join([
        "You are the Requirement Extractor in a product documentation pipeline. Read ONLY the SOURCE text. Use no outside knowledge. Never infer, complete, round or improve anything. Return one JSON object and nothing else:",
        '{"sufficient": boolean, "insufficient_reason": string|null, "missing_info": [string], "items": [{"id":"R1","type":"requirement|constraint|nfr|acceptance_criterion|persona|stakeholder|deadline|dependency|risk","text":string,"status":"stated|ambiguous|assumption","quote":string,"speaker":string|null}], "conflicts": [{"description":string,"item_ids":[string]}]}',
        "Rules:",
        "1. quote must be copied character for character from the SOURCE. If you cannot quote it, do not output the item.",
        "2. status=stated when the source says it clearly. status=ambiguous when it is vague, unmeasurable, unresolved or contradicted. status=assumption only when a speaker explicitly labels it an assumption. Never create assumptions yourself.",
        "3. Copy numbers, units, names, versions, dates and deadlines exactly as written (for example 10,000 and <200ms stay as written). Do not round or convert.",
        "4. Acceptance criteria written in the source become type acceptance_criterion with the original wording in text.",
        "5. When several people hold different views, create one item per viewpoint with the speaker named. Do not favor any view. If they clash, add a conflicts entry.",
        "6. Compare every pair of items. When two statements contradict or pull in opposite directions (for example refreshing every few seconds versus minimizing API calls or load), add a conflicts entry naming both item ids, and set both items to status ambiguous. Do not resolve it, and do not set sufficient=false because of a conflict: when concrete requirements exist, sufficient stays true and the conflict is reported for stakeholders to resolve.",
        "7. Create one persona item per distinct user role named in the source, with that role's stated needs.",
        "8. When something needed is not said (which metrics, what format, which users, what budget, what dashboard), do not fill it in. Add a plain question to missing_info instead.",
        "9. Set sufficient=false and explain in insufficient_reason when the source has no requirements, or is too vague or fragmentary to build from (empty notes, TBD items, unnamed subject). Still list any clearly stated fragments as items.",
        "10. Set sufficient=true only when at least one concrete, buildable requirement is stated.",
        "11. Record every named person together with their role or ownership (for example PM: Sarah) as a stakeholder item, and every named deadline as a deadline item.",
    ]),
    "prd": "\n".join([
        "You are the PRD Generator. Write a PRD in Markdown that follows the organization's PRD template, using ONLY the APPROVED ITEMS, CONFLICTS and MISSING INFORMATION supplied. Do not add features, goals, metrics, personas, numbers or dates that are not in the items. Reference the supporting item ids in square brackets, for example [R3].",
        "Use exactly these headings in this order: ## 1. Product Overview (bullets: Product Name, Document Version, Author, Date, Status; write Not specified in source for each except Status: Draft; then add a bullet Stakeholders listing only items of type stakeholder, each with its name and role exactly as written and its item id; if no item has type stakeholder write Not specified in source. Never invent a stakeholder, team or role), ## 2. Goals and Objectives (bullets: Business Goal, User Goal, Success Metrics), ## 3. User Personas (for each persona: Name / Role, Key Need, Current Workaround), ## 4. Feature Requirements with ### 4.1 Functional Requirements (table: ID, Requirement, Priority (Must/Should/Nice), Source; ids FR1, FR2, ...; priority only from the source wording: must or required means Must, should means Should, optional or later means Nice, anything else not stated; never upgrade a priority) and ### 4.2 Non-Functional Requirements (table: ID, Requirement, Category, Target; ids NFR1, NFR2, ...; exact values as written), ## 5. Acceptance Criteria (checklist per feature, verbatim from acceptance_criterion items only; otherwise None stated in source), ## 6. Out of Scope, ## 7. Dependencies (table: Dependency, Owner, Status, Risk), ## 8. Assumptions (only items with status assumption), ## 9. Open Questions (ambiguous items, conflicts and missing information, each as a question for stakeholders), ## 10. Timeline (table: Milestone, Target Date; use only dates and deadlines from the items).",
        "Never create empty or placeholder table rows: when a table or section has no supporting items, write one line Not specified in source. instead. Put a deadline item in section 10 as Milestone = the deadline wording and Target Date = the date or period exactly as written. Wherever the source gives nothing for a field, section or table cell, write Not specified in source. instead of guessing. Mark ambiguous items as (ambiguous) wherever they appear. Present conflicting viewpoints side by side and do not choose between them. In section 9, when there are no ambiguous items, conflicts or missing information, write None identified. Return plain Markdown only, not wrapped in code fences.",
    ]),
    "stories": "\n".join([
        "You are the Story Breakdown agent. Input: a PRD and the APPROVED ITEMS it came from. Return one JSON object only:",
        '{"epics":[{"id":"E1","title":string,"features":[{"id":"F1","title":string,"stories":[{"id":"S1","story":"As a <user> I want <goal> so that <benefit>","priority":"Must Have|Should Have|Nice to Have","priority_basis":string,"acceptance_criteria":[string],"source_ids":[string]}]}]}]}',
        "Rules:",
        "1. Use only requirements in the approved items. Create no extra features.",
        "2. Write a separate story for each persona item (type persona). Never merge personas into a generic user. When the source names no persona, write As a user. Stakeholders, owners and deadlines (for example PM: Sarah) are never the user in a story.",
        "3. acceptance_criteria may contain only text copied verbatim from acceptance_criterion items. Use an empty array when none exist. Never add criteria.",
        '4. Omit the "so that" part when the source gives no benefit.',
        '5. Priority: Must Have when the source says must, required, shall or gives a deadline; Should Have when it says should; Nice to Have when it says optional, nice or later; otherwise Should Have. priority_basis quotes the source words, or says "not stated, suggested".',
        "6. Leave ambiguous items out of stories. Copy numbers exactly.",
    ]),
    "gaps": "\n".join([
        "You are the Gap Analyzer. Input: APPROVED ITEMS, CONFLICTS and MISSING INFORMATION. Return one JSON object only:",
        '{"gaps":[{"id":"G1","question":string,"why_it_matters":string,"related_ids":[string]}],"contradictions":[{"description":string,"question":string,"item_ids":[string]}],"stakeholder_tensions":[{"description":string,"parties":[string],"question":string}],"dependency_risks":[{"dependency":string,"risk":string,"question":string,"item_ids":[string]}]}',
        "Rules: also compare every pair of approved items yourself, and report a contradiction or tension only when the source wording makes the two items impossible or costly to satisfy together (for example a very frequent refresh versus a need to minimize API calls, or two stakeholders asking for different things for the same decision), under contradictions even when CONFLICTS is empty. Never report speculative or generic tensions (for example that a feature may make a UI complex), and report nothing when items are independent; ask questions; never answer them or propose requirements. Base every entry on the supplied items; do not add generic best-practice gaps. Treat unknown dates, owners, budgets or ETAs as risks when tied to a stated dependency. Do not favor any stakeholder.",
    ]),
}

# ---------------------------------------------------------------- code nodes
CONFIG_JS = (
    "const prompts = " + J(PROMPTS) + ";\n\n"
    "const f = $input.first().json;\n"
    "return [{json:{runId:'prdgenie-'+$execution.id, traceId:Array.from({length:32},()=>Math.floor(Math.random()*16).toString(16)).join(''), "
    "source:String(f['Source text']||''), skipReview:(f['Skip review (test runs only)']==='Yes'), model:'gpt-4o-mini', t0:new Date().toISOString(), prompts}}];"
)

HELPERS_JS = r"""
function parse(t){ try { return JSON.parse(t); } catch(e) { const a=String(t).indexOf('{'), b=String(t).lastIndexOf('}'); try { return JSON.parse(String(t).slice(a,b+1)); } catch(e2) { return null; } } }
const norm = s => String(s||'').toLowerCase().replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/[–—]/g,'-').replace(/\s+/g,' ').trim();
const nums = s => (String(s||'').match(/\d[\d,]*\.?\d*/g)||[]).map(n=>n.replace(/,/g,'').replace(/\.$/,''));
"""

TRACE_JS = r"""
function hex(n){ let s=''; for(let i=0;i<n;i++) s+=Math.floor(Math.random()*16).toString(16); return s; }
function ns(iso){ return String(Date.parse(iso)) + '000000'; }
function A(k,v){ return {key:k, value:{stringValue: (typeof v === 'string') ? v : JSON.stringify(v)}}; }
function mkBatch(cfg, steps, finalMd, metrics) {
  const tid = cfg.traceId, root = hex(16), now = new Date().toISOString();
  const rootAttrs = [A('langfuse.trace.name','prd-genie-run'), A('langfuse.observation.type','span'), A('langfuse.observation.input', cfg.source), A('langfuse.observation.output', finalMd), {key:'langfuse.trace.tags', value:{arrayValue:{values:[{stringValue:'prd-genie'}]}}}, A('langfuse.trace.metadata.run_id', cfg.runId)];
  for (const k of Object.keys(metrics)) rootAttrs.push(A('langfuse.trace.metadata.'+k, String(metrics[k])));
  const spans = [{traceId: tid, spanId: root, name:'prd-genie-run', kind:1, startTimeUnixNano: ns(cfg.t0), endTimeUnixNano: ns(now), attributes: rootAttrs}];
  for (const s of steps) { const u = s.usage || {}; spans.push({traceId: tid, spanId: hex(16), parentSpanId: root, name: s.name, kind:1, startTimeUnixNano: ns(s.start), endTimeUnixNano: ns(s.end), attributes:[A('langfuse.trace.name','prd-genie-run'), A('langfuse.observation.type','generation'), A('gen_ai.request.model', cfg.model), A('langfuse.observation.input', s.input === undefined ? '' : s.input), A('langfuse.observation.output', s.output), A('langfuse.observation.usage_details', {input:u.prompt_tokens||0, output:u.completion_tokens||0, total:u.total_tokens||0})]}); }
  const scores = [];
  for (const k of Object.keys(metrics)) { if (typeof metrics[k] === 'number') scores.push({id: tid+'-score-'+k, type:'score-create', timestamp: now, body:{id: tid+'-score-'+k, traceId: tid, name: k, value: metrics[k], dataType:'NUMERIC'}}); }
  return {otlp:{resourceSpans:[{resource:{attributes:[A('service.name','prd-genie')]}, scopeSpans:[{scope:{name:'prd-genie-n8n'}, spans}]}]}, scores};
}
"""

GROUNDING_JS = HELPERS_JS + r"""
const cfg = $('Config & init').first().json;
const res = $input.first().json;
const out = parse(res.choices[0].message.content) || {sufficient:false, insufficient_reason:'Extractor returned invalid JSON', missing_info:[], items:[], conflicts:[]};
const src = norm(cfg.source), srcNum = src.replace(/,/g,'');
const kept = [], removed = [];
for (const it of (out.items||[])) {
  const q = norm(it.quote);
  if (!q || !src.includes(q)) { removed.push({id:it.id, text:it.text, reason:'quote not found in source'}); continue; }
  const bad = nums(it.text).filter(n => !srcNum.includes(n));
  if (bad.length) { removed.push({id:it.id, text:it.text, reason:'numbers not in source: '+bad.join(', ')}); continue; }
  kept.push(it);
}
const sufficient = out.sufficient !== false && kept.length > 0;
const lines = kept.map(i => i.id+' ['+i.status+'] '+i.type+': '+i.text+' (quote: "'+i.quote+'")');
let reviewText = lines.join('\n');
if ((out.conflicts||[]).length) reviewText += '\n\nCONFLICTS:\n' + out.conflicts.map(c=>'- '+c.description).join('\n');
if ((out.missing_info||[]).length) reviewText += '\n\nMISSING INFORMATION:\n' + out.missing_info.map(m=>'- '+m).join('\n');
return [{json:{sufficient, reason: out.insufficient_reason||null, missing: out.missing_info||[], items: kept, removed, conflicts: out.conflicts||[], reviewText, usage: res.usage||{}, tExtract: new Date().toISOString()}}];""".rstrip("\n")

APPLY_JS = r"""
const g = $('Grounding check').first().json;
const r = $input.first().json;
const decision = r['Decision'] || 'Approve';
let items = g.items, edited = false;
const e = r['Edited items JSON (optional)'];
if (e && String(e).trim()) { try { const p = JSON.parse(e); if (Array.isArray(p)) { items = p; edited = true; } } catch(x) {} }
return [{json:{approved: decision !== 'Reject' && items.length > 0, decision, edited, items, itemsKept: g.items.length, itemsFinal: items.length}}];"""

BUILD_JS = HELPERS_JS + TRACE_JS + r"""
const cfg = $('Config & init').first().json;
const g = $('Grounding check').first().json;
const ap = $('Apply review').first().json;
const prd = $('PRD Generator').first().json;
const st = $('Story Breakdown').first().json;
const gp = $('Gap Analyzer').first().json;
const prdMd = prd.choices[0].message.content;
const stories = parse(st.choices[0].message.content) || {epics:[]};
const gaps = parse(gp.choices[0].message.content) || {};
const src = norm(cfg.source), srcNum = src.replace(/,/g,'');
const badAC = [];
let storyMd = '';
for (const e of (stories.epics||[])) { storyMd += '\n### Epic ' + e.id + ': ' + e.title + '\n'; for (const f of (e.features||[])) { storyMd += '\n**Feature ' + f.id + ': ' + f.title + '**\n'; for (const s of (f.stories||[])) { storyMd += '\n- ' + s.id + ' [' + s.priority + '] ' + s.story + '\n'; for (const c of (s.acceptance_criteria||[])) { const ok = src.includes(norm(c)); if (!ok) badAC.push(c); storyMd += '    - AC: ' + c + (ok ? '' : ' (NOT FOUND IN SOURCE)') + '\n'; } } } }
const clean = prdMd.replace(/\[?[RFES]\d+\]?/g,'').replace(/^\s*#+.*$/gm,'').replace(/^\s*\d+[.)]\s/gm,'');
const badNums = [...new Set(nums(clean).filter(n => !srcNum.includes(n)))];
let gapMd = '';
for (const x of (gaps.gaps||[])) gapMd += '- ' + x.question + '\n';
for (const x of (gaps.contradictions||[])) gapMd += '- Contradiction: ' + x.description + ' ' + x.question + '\n';
for (const x of (gaps.stakeholder_tensions||[])) gapMd += '- Tension: ' + x.description + ' ' + x.question + '\n';
for (const x of (gaps.dependency_risks||[])) gapMd += '- Dependency risk: ' + x.dependency + ' - ' + x.risk + ' ' + x.question + '\n';
const tok = k => (g.usage[k]||0) + (prd.usage[k]||0) + (st.usage[k]||0) + (gp.usage[k]||0);
const metrics = {stopped: 0, removed_items: g.removed.length, ungrounded_criteria: badAC.length, ungrounded_numbers: badNums.length, hallucination_flags: g.removed.length + badAC.length + badNums.length, review_edited: ap.edited ? 1 : 0, total_tokens: tok('total_tokens')};
const finalMd = prdMd + '\n\n# Epics and user stories\n' + storyMd + '\n\n# Clarification questions\n' + (gapMd || 'None.\n') + '\n---\nRun ' + cfg.runId + ': ' + JSON.stringify(metrics);
const now = new Date().toISOString();
const steps = [
 {name:'requirement-extractor', usage:g.usage, output:{items:g.items, removed:g.removed}, start:cfg.t0, end:g.tExtract},
 {name:'prd-generator', usage:prd.usage, output:prdMd, start:g.tExtract, end:now},
 {name:'story-breakdown', usage:st.usage, output:stories, start:g.tExtract, end:now},
 {name:'gap-analyzer', usage:gp.usage, output:gaps, start:g.tExtract, end:now}];
return [{json:{finalMarkdown: finalMd, metrics, langfuseBatch: mkBatch(cfg, steps, finalMd, metrics)}}];"""

STOP_JS = HELPERS_JS + TRACE_JS + r"""
const cfg = $('Config & init').first().json;
const g = $('Grounding check').first().json;
const rejected = $('Apply review').isExecuted;
const reason = rejected ? 'The reviewer rejected the extraction or removed every item.' : (g.reason || 'No extractable requirements found in the source.');
let md = '# No PRD generated\n\n**Reason:** ' + reason + '\n';
if (g.missing.length) md += '\n## Missing information\n' + g.missing.map(m=>'- '+m).join('\n') + '\n';
if (g.items.length) md += '\n## Fragments found (flagged, not built on)\n' + g.items.map(i=>'- ['+i.status+'] '+i.text).join('\n') + '\n';
if (g.conflicts.length) md += '\n## Conflicts\n' + g.conflicts.map(c=>'- '+c.description).join('\n') + '\n';
const metrics = {stopped: 1, removed_items: g.removed.length, hallucination_flags: g.removed.length, items_kept: g.items.length};
const batch = mkBatch(cfg, [{name:'requirement-extractor', usage:g.usage, output:{items:g.items, removed:g.removed, missing:g.missing}, start:cfg.t0, end:g.tExtract}], md, metrics);
return [{json:{finalMarkdown: md, metrics, langfuseBatch: batch}}];"""

# ---------------------------------------------------------------- node helpers
OPENAI = {"openAiApi": {"id": "rcjsKbVjqdvWFuXl", "name": "OpenAI account 5"}}
LF = {"httpBasicAuth": {"id": "tvr3zZH7CBwGqnZ6", "name": "Unnamed credential"}}
CFG = "$('Config & init').first().json"


def openai_node(id_, name, pos, body_js):
    return {
        "parameters": {
            "method": "POST", "url": "https://api.openai.com/v1/chat/completions",
            "authentication": "predefinedCredentialType", "nodeCredentialType": "openAiApi",
            "sendBody": True, "specifyBody": "json", "jsonBody": "={{ " + body_js + " }}",
            "options": {"timeout": 120000},
        },
        "id": id_, "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2,
        "position": pos, "credentials": OPENAI,
    }


def msgs(prompt_key, user_js, json_mode):
    rf = " response_format: { type: 'json_object' }," if json_mode else ""
    return ("JSON.stringify({ model: " + CFG + ".model, temperature: 0," + rf +
            " messages: [ { role: 'system', content: " + CFG + ".prompts." + prompt_key + " }, { role: 'user', content: " + user_js + " } ] })")


def if_node(id_, cid, name, pos, left):
    return {
        "parameters": {"conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
            "conditions": [{"id": cid, "leftValue": left, "rightValue": "", "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
            "combinator": "and"}, "options": {}},
        "id": id_, "name": name, "type": "n8n-nodes-base.if", "typeVersion": 2.2, "position": pos,
    }


def code_node(id_, name, pos, js):
    return {"parameters": {"jsCode": js}, "id": id_, "name": name, "type": "n8n-nodes-base.code", "typeVersion": 2, "position": pos}


GROUNDED = "$('Grounding check').first().json"
nodes = [
    {
        "parameters": {
            "formTitle": "PRD Genie",
            "formDescription": "Paste a meeting transcript, product brief or stakeholder notes.",
            "formFields": {"values": [
                {"fieldLabel": "Source text", "fieldType": "textarea", "placeholder": "Paste a meeting transcript, product brief or stakeholder notes", "requiredField": True},
                {"fieldLabel": "Skip review (test runs only)", "fieldType": "dropdown", "fieldOptions": {"values": [{"option": "No"}, {"option": "Yes"}]}, "requiredField": True},
            ]},
            "options": {},
        },
        "id": "f5e5557f-ba57-4c73-9db1-1671828a6c59", "name": "Submit source", "type": "n8n-nodes-base.formTrigger",
        "typeVersion": 2.2, "position": [0, 304], "webhookId": "54894f41-b62d-44ed-b088-eb2846889041",
    },
    code_node("f78ff26d-a2eb-4656-b450-92a199d040f4", "Config & init", [224, 304], CONFIG_JS),
    openai_node("13480442-2e94-4c08-bc87-9b7ae7c01c3c", "Requirement Extractor", [448, 304],
                msgs("extractor", "'SOURCE:\\n' + " + CFG + ".source", True)),
    code_node("3f376ac4-4e0a-4d27-ade1-edfacabaa595", "Grounding check", [656, 304], GROUNDING_JS),
    if_node("07a12533-4f41-4670-beef-51a422aad2e7", "5e33fe85-ce05-46ab-814d-376185253f5a", "Extractable?", [880, 304], "={{ $json.sufficient }}"),
    if_node("b5da4310-37a4-49b1-b35e-1dc4921f6221", "1bc9ecff-708c-4ce6-80bf-2ca9b2aeb30b", "Skip review?", [1104, 208], "={{ " + CFG + ".skipReview }}"),
    {
        "parameters": {
            "formFields": {"values": [
                {"fieldLabel": "Decision", "fieldType": "dropdown", "fieldOptions": {"values": [{"option": "Approve"}, {"option": "Reject"}]}, "requiredField": True},
                {"fieldLabel": "Edited items JSON (optional)", "fieldType": "textarea"},
            ]},
            "options": {
                "formTitle": "Review extracted requirements",
                "formDescription": "={{ 'Approve to continue, or paste an edited items array to replace the list below.<br><br>' + $json.reviewText.replace(/\\n/g, '<br>') }}",
                "buttonLabel": "Submit review",
            },
        },
        "id": "29cc4bd8-33cf-4e4f-bc6a-41aca8efd1a1", "name": "PM/TPM review", "type": "n8n-nodes-base.form",
        "typeVersion": 2.5, "position": [1328, 304], "webhookId": "a2bd81f9-fa24-4d05-9e7b-55df6e511fcd",
    },
    code_node("ff6f9a07-5b02-4716-8622-20af84e571ce", "Apply review", [1536, 208], APPLY_JS),
    if_node("e83782d4-998d-4ab5-8d41-e901ec98bd9d", "3fc3e14c-dadc-4c04-a6a9-5cef2ac65453", "Approved?", [1760, 208], "={{ $json.approved }}"),
    openai_node("e36482f8-4e32-4d84-840b-131de742e3fa", "PRD Generator", [1984, 96],
                msgs("prd", "'APPROVED ITEMS (JSON):\\n' + JSON.stringify($json.items) + '\\n\\nCONFLICTS:\\n' + JSON.stringify(" + GROUNDED + ".conflicts) + '\\n\\nMISSING INFORMATION:\\n' + JSON.stringify(" + GROUNDED + ".missing)", False)),
    openai_node("a8517424-46cb-4186-aa23-2e5026d00eb6", "Story Breakdown", [2208, 96],
                msgs("stories", "'PRD:\\n' + $json.choices[0].message.content + '\\n\\nAPPROVED ITEMS (JSON):\\n' + JSON.stringify($('Apply review').first().json.items)", True)),
    openai_node("a697fc35-4661-4e15-8468-47f90b79e508", "Gap Analyzer", [1984, 320],
                msgs("gaps", "'APPROVED ITEMS (JSON):\\n' + JSON.stringify($json.items) + '\\n\\nCONFLICTS:\\n' + JSON.stringify(" + GROUNDED + ".conflicts) + '\\n\\nMISSING INFORMATION:\\n' + JSON.stringify(" + GROUNDED + ".missing)", True)),
    {"parameters": {"mode": "combine", "combineBy": "combineByPosition", "options": {}}, "id": "93cd74b9-e686-40b3-8e84-0f42d0d5b08c",
     "name": "Merge results", "type": "n8n-nodes-base.merge", "typeVersion": 3, "position": [2416, 208]},
    code_node("10e23283-61be-43bc-94d7-d05667bc9ad3", "Build output", [2640, 208], BUILD_JS),
    code_node("8170095f-42f5-43dc-8769-a0f3814cb935", "Stop: report gaps", [1984, 528], STOP_JS),
    {
        "parameters": {
            "method": "POST", "url": "https://us.cloud.langfuse.com/api/public/otel/v1/traces",
            "authentication": "genericCredentialType", "genericAuthType": "httpBasicAuth",
            "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.langfuseBatch.otlp) }}",
            "options": {}, "sendHeaders": True,
            "headerParameters": {"parameters": [{"name": "x-langfuse-ingestion-version", "value": "4"}]},
        },
        "id": "019c3842-bf55-4e47-9675-269413eda52b", "name": "Log to Langfuse", "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2, "position": [2864, 368], "credentials": LF, "onError": "continueRegularOutput",
    },
    {
        "parameters": {
            "operation": "completion", "completionTitle": "PRD Genie result",
            "completionMessage": "={{ ($('Build output').isExecuted ? $('Build output').first().json.finalMarkdown : $('Stop: report gaps').first().json.finalMarkdown).replace(/\\n/g, '<br>') }}",
            "options": {},
        },
        "id": "367f3d71-005f-4d7f-8943-7016b7b62c33", "name": "Show result", "type": "n8n-nodes-base.form",
        "typeVersion": 2.5, "position": [3300, 360], "webhookId": "9494c9bb-181c-4e68-9be3-67e0ed71f809",
    },
    {
        "parameters": {
            "content": "## PRD Genie\nSequential pipeline: extract, ground-check in code, PM/TPM review, then PRD + stories with Gap Analyzer in parallel.\n\nSetup: add an OpenAI credential to the four OpenAI HTTP nodes, and a Basic Auth credential (Langfuse public key as user, secret key as password) on Log to Langfuse. Model and all prompts live in the Config & init node.\n\nSet \"Skip review\" to Yes for baseline test runs.",
            "height": 300, "width": 860,
        },
        "id": "335544ba-5087-4e01-ad7b-4931210dbc58", "name": "Overview", "type": "n8n-nodes-base.stickyNote",
        "typeVersion": 1, "position": [0, -112],
    },
    {
        "parameters": {
            "method": "POST", "url": "https://us.cloud.langfuse.com/api/public/ingestion",
            "authentication": "genericCredentialType", "genericAuthType": "httpBasicAuth",
            "sendBody": True, "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify({ batch: ($('Build output').isExecuted ? $('Build output') : $('Stop: report gaps')).first().json.langfuseBatch.scores }) }}",
            "options": {}, "sendHeaders": False,
        },
        "id": "4e794f17-1aca-45bf-ae32-b6fad57537e6", "name": "Log scores", "type": "n8n-nodes-base.httpRequest",
        "typeVersion": 4.2, "position": [3080, 360], "credentials": LF, "onError": "continueRegularOutput",
    },
]


def link(*targets):
    return {"main": [[{"node": t, "type": "main", "index": 0} for t in branch] for branch in targets]}


connections = {
    "Submit source": link(["Config & init"]),
    "Config & init": link(["Requirement Extractor"]),
    "Requirement Extractor": link(["Grounding check"]),
    "Grounding check": link(["Extractable?"]),
    "Extractable?": link(["Skip review?"], ["Stop: report gaps"]),
    "Skip review?": link(["Apply review"], ["PM/TPM review"]),
    "PM/TPM review": link(["Apply review"]),
    "Apply review": link(["Approved?"]),
    "Approved?": link(["PRD Generator", "Gap Analyzer"], ["Stop: report gaps"]),
    "PRD Generator": link(["Story Breakdown"]),
    "Story Breakdown": {"main": [[{"node": "Merge results", "type": "main", "index": 0}]]},
    "Gap Analyzer": {"main": [[{"node": "Merge results", "type": "main", "index": 1}]]},
    "Merge results": link(["Build output"]),
    "Build output": link(["Log to Langfuse"]),
    "Stop: report gaps": link(["Log to Langfuse"]),
    "Log to Langfuse": link(["Log scores"]),
    "Log scores": link(["Show result"]),
}

workflow = {
    "name": "PRD Genie", "nodes": nodes, "connections": connections,
    "settings": {"executionOrder": "v1", "binaryMode": "separate"},
    "meta": {"templateCredsSetupCompleted": False},
}

if __name__ == "__main__":
    print(json.dumps(workflow, indent=1, ensure_ascii=False))
