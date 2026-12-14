from pathlib import Path
from html import escape
import json,textwrap
from model import routes, stops
root=Path(__file__).resolve().parent
site=root.parents[1]
from content import groups, tools
h=lambda x:escape(str(x),quote=True)
def icon(mark,alt=''):
    if mark: return f'<svg class="tool-icon" viewBox="0 0 72 72" aria-hidden="true"><use href="#brand-{mark}"/></svg>'
    return f'<span class="initial" aria-hidden="true">{h(alt)}</span>'
def directory():
    out=[]
    for name,keys in groups:
        entries=[]
        for k in keys.split():
            t=tools[k]
            cross=[f'<a href="#workflow-{r.key}">{h(r.name)}</a>' for r in routes if k in r.members.split()]
            if k=='aios':cross.append('<a href="#bench">Evaluation workbench</a>')
            if t.url:cross.append(f'<a href="{h(t.url)}">{"Build Notes" if k=="ra" else "Website"} ↗</a>')
            initials={'cal':'31','api':'{ }','ra':'RA','tracker':'▤'}.get(k,'•')
            entries.append(f'<details id="tool-{k}" class="tool-entry"><summary>{icon(t.mark,initials)}<span class="tool-name"><b>{h(t.title)}</b><span>{h(t.role)}</span></span><span class="state">{h(t.state)}</span><span class="price">{h(t.bill)}</span><span class="expand" aria-hidden="true">+</span></summary><div class="tool-body"><p>{h(t.use)}</p><div class="links">{"".join(cross)}</div></div></details>')
        out.append(f'<section class="tool-group"><h3>{h(name)}</h3>{"".join(entries)}</section>')
    return ''.join(out)
def label(x,y,v,cl='',align='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" class="{cl}">{h(v)}</text>'
def mark(m,x,y,size=18):
    return f'<use href="#brand-{m}" x="{x}" y="{y}" width="{size}" height="{size}" aria-hidden="true"/>' if m else ''
def track(d,cls='track'):
    return f'<path class="{cls}" d="{d}"/>'
ys=[155,322,478,655,834,1008]
post=['Personal outreach','Superhuman','Todoist / Calendar','Approved release','Ghost / LinkedIn','Test or act']
lines={
'A':['M212 155H235L267 123H512L544 155H851','M235 155L270 190H511L546 155'],
'B':['M212 322H851','M328 322L360 354V384'],
'C':['M212 478H851','M360 416V446L392 478'],
'D':['M212 655H851','M464 655L511 608H617L664 655','M745 655L778 688V733'],
'E':['M212 834H851','M778 764V807L805 834'],
'F':['M212 1008H851']}
# Captions use the same product marks and directory entries in both views.
outcome_tools = {
    'B': [('sh','Superhuman',0)],
    'C': [('todo','Todoist',0),('cal','Calendar',83)],
    'E': [('ghost','Ghost',0),('li','LinkedIn',74)]
}
def outcome_caption(route,y,fallback):
    if route not in outcome_tools:
        return label(1025,y,fallback,'after','start')
    parts=[]
    for key,name,offset in outcome_tools[route]:
        x=1025+offset
        parts.append(f'<a href="#tool-{key}" aria-label="{name} directory entry">'+mark(tools[key].mark,x,y-14,17)+label(x+20,y,name,'after','start')+'</a>')
    return ''.join(parts)
def pocket_action(r):
    result=h(r.after)
    for key,name,_ in outcome_tools.get(r.key,[]):
        result=result.replace(name,f'<a class="inline-product" href="#tool-{key}">{icon(tools[key].mark)}{name}</a>')
    return result
def stop_target(st):
    return '#tool-'+st.tool if st.tool else '#workflow-'+st.route

def station(st):
    x,y=st.x,st.y
    if st.side=='shared':
        w=174 if st.key=='de' else 154
        shape=f'<rect x="{x-w/2}" y="{y-15}" width="{w}" height="30" rx="15" class="recordbody"/>'+mark(st.mark,x-w/2+9,y-9,18)+label(x+9,y+5,st.label,'recordlabel')
    else:
        if st.kind=='agent': shape=f'<circle cx="{x}" cy="{y}" r="9" class="agent-dot"/>'
        elif st.kind=='record':shape=f'<rect x="{x-16}" y="{y-8}" width="32" height="16" rx="8" class="recordbody"/>'
        elif st.kind=='human':shape=f'<path d="M{x} {y-10}l10 10-10 10-10-10z" class="gate"/>'
        else: shape=f'<rect x="{x-7}" y="{y-7}" width="14" height="14" rx="2" class="app-dot"/>'
        first=y-32 if st.side=='above' else y+30
        tx=x+9 if st.mark else x
        titlewidth=len(st.label)*7.65
        shape+=mark(st.mark,tx-titlewidth/2-20,first-14,16)+label(tx,first,st.label,'stopname')+label(x,first+19,st.action,'action')
    target=stop_target(st)
    return f'<a href="{target}" class="station-hit" data-stop="{st.key}" data-routes="{" ".join(st.route)}" aria-label="{h(st.label+" · "+st.action)}"><title>{h(st.label+" · "+st.action)}</title><rect x="{x-72}" y="{y-(52 if st.side=="above" else 18)}" width="144" height="{38 if st.side=="shared" else 73}" rx="7" class="hitbox"/>{shape}</a>'
def map_svg():
    out=['<svg id="diagram" viewBox="0 0 1240 1100" xmlns="http://www.w3.org/2000/svg" role="group" aria-labelledby="svg-title svg-desc"><title id="svg-title">The Working Underground</title><desc id="svg-desc">Six colored routes travel from left to right through my decision column to the outcome. Granola notes and GitHub change records serve two routes each. A gold circuit represents continuous evaluation across the network.</desc>',
    '<rect x="15" y="21" width="1210" height="1060" rx="23" class="circuit"/><path d="m1198 15 10 6-10 6z M51 1075l-10 6 10 6z" fill="#a17b2e"/>',
    '<a href="#bench" class="circuit-link"><rect x="48" y="5" width="356" height="30" fill="#fbfaf4"/>'+label(58,26,'AI OPERATING SYSTEM  /  CONTINUOUS IMPROVEMENT','goldlabel','start')+'</a>',
    label(45,69,'WORKFLOW','axis','start'),label(218,69,'WORK AND EVIDENCE','axis','start'),label(865,69,'MY DECISION','axis','middle'),label(1025,69,'BUSINESS OUTCOME','axis','start'),
    '<path d="M865 84V1050" class="gate-spine"/>']
    for i,(r,y) in enumerate(zip(routes,ys)):
        if i:out.append(f'<line x1="38" x2="1202" y1="{[0,248,399,547,748,917][i]}" y2="{[0,248,399,547,748,917][i]}" class="gridline"/>')
        out.append(f'<g data-routes="{r.key}" style="--line:{r.color}">')
        for d in lines[r.key]:out.append(track(d))
        out.append(track(f'M879 {y}H1003','posttrack')+f'<path d="M997 {y-6}l10 6-10 6z" fill="{r.color}"/>')
        out.append(f'<a href="#workflow-{r.key}" class="route-title"><rect x="44" y="{y-44}" width="28" height="25" rx="4" fill="{r.color}"/>'+label(58,y-26,r.key,'routeletter')+''.join(label(44,y+3+23*j,w,'routename','start') for j,w in enumerate(textwrap.wrap(r.name,15)))+'</a>')
        out.append(f'<a href="#workflow-{r.key}" class="gate-link" aria-label="{h(r.name+" decision: "+r.decision)}"><path d="M865 {y-11}l11 11-11 11-11-11z" class="gate"/>')
        for j,w in enumerate(textwrap.wrap(r.decision,15)):out.append(label(879,y+25+j*18,w,'decision','start'))
        out.append('</a>')
        words=textwrap.wrap(r.outcome,19,break_on_hyphens=False)
        top=y+4-(len(words)-1)*11
        for j,w in enumerate(words):out.append(label(1025,top+j*23,w,'outcome','start'))
        out.append(outcome_caption(r.key,top+len(words)*23,post[i])+'</g>')
    out.append('<g data-routes="A">'+label(44,214,'Employer & investor','action','start')+label(44,230,'sources','action','start')+'</g>')
    for s in stops:
        r=next(r for r in routes if r.key==s.route[0])
        out.append(f'<g style="--line:{r.color}">{station(s)}</g>')
    out.append('</svg>')
    return ''.join(out)
def badge(r):return f'<span class="letter" style="background:{r.color}">{r.key}</span>'
def workflow(r):
    return f'<article id="workflow-{r.key}" class="workflow" style="--line:{r.color}"><div class="workflow-title">{badge(r)}<h3>{h(r.name)}</h3></div><p>{h(r.lead)}</p><p>{h(r.handoff)}</p><div class="take"><b>What I’ve learned</b><p>{h(r.lesson)}</p></div></article>'
def pocket(r):
    methods={
        'A':'Claude and my ChatGPT dot (Emmit) research independently. Claude delivers to Google Docs. Emmit verifies the evidence. ChatGPT compares the results with active prospects in my Opportunity Tracker and suggests priorities. I choose whom to approach.',
        'B':'I read the correspondence and select meeting notes. Relationship Agent surfaces details and possible follow-ups. I weigh whether a note or introduction would be useful and choose what to share.',
        'C':'My ChatGPT dot (Emmit) watches Gmail and Calendar, prepares meeting briefs and checks Granola notes for promises. I confirm the action and timing.',
        'D':'I define the behavior. Codex builds and tests. Claude Code reviews independently, Codex verifies the findings and GitHub holds the evidence.',
        'E':'I develop the argument with ChatGPT, edit in Ulysses and create each post’s image with Google Gemini. For Build Notes, I check the draft against the pull request.',
        'F':'I review buyer notes and research. ChatGPT proposes competing explanations and challenges my assumptions. I choose which test or action to take.'}
    buttons=''.join(
        f'<a class="pstop" data-stop="{s.key}" href="{stop_target(s)}"><i aria-hidden="true" class="pmark {s.kind}"></i>{h(s.label)} · {h(s.action)}</a>'
        for s in stops if r.key in s.route
    )
    return f'<article class="pocketcard" data-routes="{r.key}" style="--line:{r.color}"><div class="workflow-title">{badge(r)}<h3>{h(r.name)}</h3></div><p>{methods[r.key]}</p><div class="pocket-stops">{buttons}</div><div class="p-final"><span>My decision</span><b>{r.decision}</b><span>Outcome</span><b>{r.outcome}</b></div><p>{pocket_action(r)}.</p></article>'
bench=[
('Established','Claude Code','Independent engineering assurance','The full audit and a later GitHub review both produced findings that the project could check. A manual run of the weekly routine also worked. December 18 is the first test of unattended execution.','cc'),
('Active trial','Google Gemini','Independent design critique','Gemini creates the images for my posts. I’m testing a second use for it as a design collaborator. For this page, it suggested aligning all six decisions. I kept that idea and revised how it depicted engineering review.','gem'),
('Active trial','GitHub Copilot','Extra implementation capacity','Routine review consumed credits quickly. I gave Copilot one bounded implementation task to assess useful output, rework and cost. I’ll decide whether to keep Pro before its December renewal.','copilot'),
('Pilot','Claude Cowork','Unattended research delivery','Two manually started baseline runs reached the shared document. Emmit independently retrieved and processed them. The next test is whether the configured assignments complete without me on December 16 and 17.','cowork'),
('Occasional use','Perplexity','Another route to primary sources','I already have annual access. I’m looking for questions where a second discovery tool yields useful evidence I would otherwise miss.','perp'),
('Queued','NotebookLM and Clay','Source-grounded briefs and prospect enrichment','NotebookLM has a separate question to answer about tracing a brief to its sources. For Clay, I’ll compare verified contacts, false matches and credits spent on a small sample.','')]
past=[
 ('GitHub Copilot','Routine PR review scaled back','Review used much of the allowance. Keeping a separate reviewer still made sense, and Claude Code now has that responsibility. The reserve implementation trial is a separate decision.'),
 ('Wispr Flow','Paid plan canceled','I canceled the paid plan in November. Occasional dictation is still an option.'),
 ('n8n and Claude Duet','Deferred','A shared document handled the first cross-platform handoff. A new automation layer or another coordinator would need a specific job the current setup struggles to do.'),
 ('Vercel, Comet and Grok','Possible future tests','I’ll revisit hosting if Relationship Agent outgrows its personal environment. Browser automation and leads from X each need a real assignment and evidence of value.')]
def tiles():
    cards=[]
    for state,name,job,copy,tool in bench:
        trial='trial' if state in ('Active trial','Pilot') else ''
        link=f'<a href="#tool-{tool}">Directory entry ↗</a>' if tool else ''
        cards.append(f'<article class="bench-item"><small class="tag {trial}">{h(state)}</small><h3>{h(name)}</h3><b>{h(job)}</b><p>{h(copy)}</p>{link}</article>')
    return ''.join(cards)
def render():
    home=(site/'index.html').read_text()
    analytics='<script>'+home.split('<!-- Cloudflare Web Analytics.',1)[1].split('<script>',1)[1].split('</script>',1)[0]+'</script>'
    css=(root/'page.css').read_text()
    html=(root/'page.html').read_text()
    tmap={
      'CSS':css,'DEFS':(root/'marks.svg').read_text().replace('</svg>', (root/'calendar.svg').read_text()+'</svg>',1),'ANALYTICS':analytics,'MAP':map_svg(),
      'CHIPS':''.join(f'<button type="button" class="chip" data-pick="{r.key}" style="--line:{r.color}" aria-pressed="false"><i>{r.key}</i>{h(r.name)}</button>' for r in routes),
      'POCKET':''.join(pocket(r) for r in routes),'WORKFLOWS':''.join(workflow(r) for r in routes),'DIRECTORY':directory(),
      'BENCH':tiles(),'HISTORY':''.join(f'<article><small>{h(status)}</small><h3>{h(name)}</h3><p>{h(copy)}</p></article>' for name,status,copy in past),
      'STOPS':json.dumps({s.key:[s.label,s.action,s.detail,stop_target(s),s.route] for s in stops},ensure_ascii=False),
      'ROUTES':json.dumps({r.key:[r.name,r.decision,r.outcome] for r in routes},ensure_ascii=False),
      'JS':(root/'page.js').read_text()}
    for k,v in tmap.items():html=html.replace('@@'+k+'@@',v)
    assert '@@' not in html
    (site/'toolkit/index.html').write_text(html)
if __name__=='__main__':render()
