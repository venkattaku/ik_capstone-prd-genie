#!/usr/bin/env python3
"""Writes docs/architecture.svg (PNG rendered separately)."""
W,H=1400,640
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
'<rect width="100%" height="100%" fill="#ffffff"/>',
'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#475569"/></marker></defs>',
'<text x="40" y="44" font-size="26" font-weight="bold" fill="#0f172a">PRD Genie – n8n workflow architecture</text>']
def box(x,y,w,h,t1,t2,fill,stroke,tc="#0f172a"):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    o.append(f'<text x="{x+w/2}" y="{y+h/2-(4 if t2 else -5)}" text-anchor="middle" font-size="15" font-weight="bold" fill="{tc}">{t1}</text>')
    if t2: o.append(f'<text x="{x+w/2}" y="{y+h/2+16}" text-anchor="middle" font-size="12" fill="{tc}">{t2}</text>')
def arrow(x1,y1,x2,y2,label=None,dash=False):
    d=' stroke-dasharray="6 4"' if dash else ''
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2"{d} marker-end="url(#a)"/>')
    if label: o.append(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-6}" text-anchor="middle" font-size="12" fill="#475569">{label}</text>')
IN,CODE,LLM,HUM,OUT=("#e0f2fe","#0284c7"),("#f1f5f9","#64748b"),("#ede9fe","#7c3aed"),("#fef3c7","#d97706"),("#dcfce7","#16a34a")
y=110;h=70
box(40,y,150,h,"Submit source","n8n Form Trigger",*IN)
box(230,y,150,h,"Config &amp; init","model, prompts, ids",*CODE)
box(420,y,170,h,"Requirement Extractor","LLM · JSON",*LLM)
box(630,y,170,h,"Grounding check","code · quote + number check",*CODE)
box(840,y,130,h,"Extractable?","IF",*CODE)
box(1010,y,150,h,"PM/TPM review","form · approve / edit",*HUM)
box(1200,y,160,h,"Approved?","IF",*CODE)
for a,b in [(190,230),(380,420),(590,630),(800,840),(970,1010),(1160,1200)]: arrow(a,y+h/2,b,y+h/2)
o.append('<text x="1005" y="100" font-size="12" fill="#475569">skipped when "Skip review" = Yes</text>')
# parallel branch
box(1000,300,170,h,"PRD Generator","LLM · prd_template.md",*LLM)
box(1210,300,150,h,"Story Breakdown","LLM · JSON",*LLM)
box(1000,410,170,h,"Gap Analyzer","LLM · parallel branch",*LLM)
arrow(1280,y+h,1085,300,"yes")
arrow(1170,335,1210,335)
arrow(1280,y+h,1085,410,None,True)
box(1000,520,170,h,"Merge results","by position",*CODE)
arrow(1285,370,1120,520)
arrow(1085,480,1085,520)
# stop path
box(630,300,200,h,"Stop: report gaps","no PRD · missing info",*OUT)
arrow(905,y+h,730,300,"no")
arrow(1280,y+h,830,330,"rejected",True)
# output
box(630,520,200,h,"Build output","PRD + stories + questions + metrics",*OUT)
arrow(1000,555,830,555)
box(300,410,230,h,"Log to Langfuse","OTel trace: 1 span + 1 generation / agent",*CODE)
box(300,520,230,h,"Log scores","hallucination_flags, tokens, …",*CODE)
box(40,520,200,h,"Show result","form completion page",*OUT)
arrow(730,520,530,455)
arrow(730,370,530,430,None,True)
arrow(415,480,415,520)
arrow(300,555,240,555)
o.append('<rect x="40" y="250" width="200" height="130" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>')
for i,(c,t) in enumerate([(IN,"Input"),(CODE,"Code / logic"),(LLM,"OpenAI call (gpt-4o-mini)"),(HUM,"Human review"),(OUT,"Output")]):
    yy=265+i*22
    o.append(f'<rect x="54" y="{yy}" width="16" height="14" rx="3" fill="{c[0]}" stroke="{c[1]}" stroke-width="2"/><text x="80" y="{yy+12}" font-size="12" fill="#0f172a">{t}</text>')
o.append('</svg>')
open('docs/architecture.svg','w').write('\n'.join(o))
