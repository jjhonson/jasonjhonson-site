from pathlib import Path
from html import escape as esc
import json
from content import tools,groups,routes,updated
root=Path(__file__).parent
site = root.parents[1]
def defs():
 return (root / 'marks.svg').read_text().strip()
def logo(mark,fallback=''):
 if not mark:return '<span class="monogram" aria-hidden="true">'+esc(fallback)+'</span>'
 return f'<svg class="logo" aria-hidden="true" viewBox="0 0 72 72"><use href="#brand-{mark}"/></svg>'
def tool_logo(key):
 t=tools[key];return logo(t.mark,{'ra':'ra','api':'{ }'}.get(key,''))
paths={
'A':['M190 74 H208 L232 50 H432 L456 74 H937','M208 74 L232 98 H432 L456 74'],
'B':['M190 150 H245 L278 183 L311 150 H937'],
'C':['M190 215 H246 L278 183 L310 215 H937','M398 235 H462 L482 215'],
'D':['M190 284 H323 L390 351 L457 284 H661 L695 318 L729 284 H937','M494 284 L517 261 H589 L612 284'],
'E':['M190 351 H662 L695 318 L728 351 H937','M662 351 H728'],
'F':['M190 414 H327 L390 351 L453 414 H937'],
'G':['M190 477 H258 L272 463 H402 L416 477 H937']}
# x/y on a track, label origin, action at this stop. Transfer stations have a common plate.
stops=[
 ('cowork','A',289,50,240,37,'Research prospects'),('docs','A',399,50,373,37,'Deliver findings'),
 ('emmit','A',324,98,269,118,'Search independently'),('emmit','A',564,74,526,57,'Check both batches'),
 ('gran','BC',278,183,278,183,'Meeting record'),('ra','B',448,150,404,135,'Recall context'),('sh','B',696,150,647,135,'Send a note'),
 ('emmit','C',536,215,493,198,'Prepare and follow up'),('gmail','C',402,235,344,248,'Email thread'),('todo','C',688,215,649,199,'Track the promise'),
 ('chat','DEF',390,351,390,351,'Think, design, write'),('codex','D',491,284,463,305,'Build and test'),
 ('cc','D',557,261,514,245,'Independent review'),('codex','D',614,284,573,306,'Check findings'),
 ('github','DE',695,318,695,318,'Engineering record'),('ghost','E',774,351,745,372,'Publish'),
 ('docs','G',337,463,288,449,'Try a handoff')]
names={'emmit':'ChatGPT dot (Emmit)','cowork':'Claude Cowork','ra':'Relationship Agent'}
h=lambda s:esc(s,quote=True)
def text(x,y,s,cls,anchor='start'):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{h(s)}</text>'
def mark_svg(mark,x,y,w):
 return f'<use href="#brand-{mark}" x="{x}" y="{y}" width="{w}" height="{w}"/>' if mark else ''
def route_map():
 s=['<svg class="atlas" viewBox="0 0 1230 515" xmlns="http://www.w3.org/2000/svg" role="group" aria-labelledby="map-title map-desc"><title id="map-title">The Working Underground</title><desc id="map-desc">Seven journeys read left to right. Granola joins relationships and commitments. ChatGPT joins product, publishing and strategy. GitHub joins product and publishing. Diamonds are decisions I make.</desc>']
 for x,label in [(10,'WORKFLOW'),(190,'TOOLS & HANDOFFS'),(813,'MY DECISION'),(950,'BUSINESS OUTCOME')]:s.append(text(x,14,label,'microhead'))
 s.append('<path d="M10 22H1216" stroke="#d7d7cc"/>')
 for r in routes:
  k,y=r.key,r.y
  s.append(f'<g data-routes="{k}"><g fill="none" stroke="{r.color}" stroke-width="5.7" stroke-linejoin="round" stroke-linecap="round">')
  for i,p in enumerate(paths[k]):
   dashed=' stroke-dasharray="5 5"' if k=='D' and i==1 else ''
   s.append(f'<path d="{p}"{dashed}/>')
  s.append(f'</g><rect x="10" y="{y-10}" width="20" height="20" rx="4" fill="{r.color}"/>')
  s.append(text(20,y+4,k,'letter','middle')+text(38,y+5,r.short,'rtitle'))
  s.append(f'<path d="M190 {y-4}v8" stroke="{r.color}" stroke-width="4"/><path d="M853 {y-6}l6 6 -6 6 -6 -6Z" fill="#22251e"/>')
  s.append(text(853,y-13,r.decision,'decision','middle'))
  s.append(f'<a href="#line-{k}" aria-label="{h(r.goal)}. Read {h(r.title)}."><rect x="932" y="{y-5}" width="10" height="10" rx="1" fill="#fbfaf4" stroke="{r.color}" stroke-width="3.5"/>'+text(952,y+5,r.goal,'goal')+'</a>')
  if k=='A':
   s.append('<a href="#line-A" aria-label="Career Strategy: rank opportunities"><circle cx="705" cy="74" r="4.7" class="point"/>'+text(705,99,'Career Strategy · rank','stage','middle')+'</a>')
  if k=='F':s.append(text(578,401,'Challenge the assumptions','hint','middle'))
  if k=='G':s.append(text(620,465,'Record what changed','hint','middle'))
  s.append('</g>')
 for i,(key,rs,x,y,lx,ly,action) in enumerate(stops):
  t=tools[key];name=names.get(key,t.title)
  label={('emmit','Search independently'):'Emmit · research',('emmit','Check both batches'):'Emmit · reconcile',('emmit','Prepare and follow up'):'Emmit · prepare',('codex','Build and test'):'Codex · build',('codex','Check findings'):'Codex · verify'}.get((key,action),name)
  shared=len(rs)>1
  s.append(f'<a href="#tool-{key}" data-station="{i}" data-routes="{" ".join(rs)}" class="station" aria-label="{h(name)}, {h(action)}"><title>{h(name)} · {h(action)}</title><circle cx="{x}" cy="{y}" r="13" class="hit"/>')
  if shared:
   w={'gran':92,'chat':102,'github':89}[key]
   s.append(f'<rect x="{x-w/2}" y="{y-12}" width="{w}" height="24" rx="12" class="plate"/>')
   s.append(mark_svg(t.mark,x-w/2+8,y-8,16)+text(x-w/2+29,y+5,name,'hubname'))
  else:
   s.append(f'<circle cx="{x}" cy="{y}" r="4.7" class="point"/>')
   s.append(mark_svg(t.mark,lx,ly-12,15)+text(lx+19 if t.mark else lx,ly,label,'stationname'))
  s.append('</a>')
 s.append('</svg>')
 return ''.join(s)
def badge(r):
 return f'<span class="badge" style="--route:{r.color}">{r.key}</span>'
def route_list():
 return ''.join(f'<article class="journey" style="--route:{r.color}" id="line-{r.key}"><div>{badge(r)}<h3>{r.title}</h3></div><p>{r.narrative}</p><small>{r.goal}</small></article>' for r in routes)
def pocket():
 return ''.join(f'<article class="strip" style="--route:{r.color}" data-routes="{r.key}"><h3>{badge(r)}{r.title}</h3><strong>{r.goal}</strong><p>{r.pocket}</p><p class="call">◆ &nbsp;My decision · {r.decision}</p><div class="strip-tools">'+''.join(f'<a href="#tool-{k}">{tool_logo(k)}{h(names.get(k,tools[k].title))}</a>' for k in r.tools if k not in ['supa','codespaces'])+f'</div><a class="plain" href="#line-{r.key}">Read this workflow</a></article>' for r in routes)
def directory():
 out=[]
 for category,ids in groups:
  out.append(f'<section class="directory-group"><h3>{category}</h3>')
  for k in ids:
   t=tools[k]
   linked=' '.join(f'<a href="#line-{r.key}">{r.title}</a>' for r in routes if k in r.tools)
   out.append(f'<details class="entry" id="tool-{k}"><summary>{tool_logo(k)}<span class="identity"><b>{h(t.title)}</b><span>{h(t.role)}</span></span><span class="status">{h(t.state)}</span><span class="bill">{h(t.bill)}</span><span class="plus" aria-hidden="true"></span></summary><div class="entry-body"><p>{h(t.use)}</p><div class="entry-links">{linked}<a href="{h(t.url)}">{"Build Notes" if k=="ra" else "Product website"} ↗</a></div></div></details>')
  out.append('</section>')
 return ''.join(out)
def entries(items):
 return ''.join(f'<article class="mini"><div class="miniicon">{logo(mark,alt)}</div><div><small>{state}</small><h3>{title}</h3><p>{copy}</p></div></article>' for title,state,mark,alt,copy in items)
bench=[
 ('Claude Cowork','Active trial','claude','','The shared-document handoff worked in two manually initiated runs. The next test is whether scheduled assignments complete without me and whether the next batch reflects my feedback.'),
 ('Clay','Next experiment','','Cl','I’ll give Clay a small sample of companies and compare its results with my existing prospecting workflow. I care about verified contacts, false matches, useful new leads and credits spent.'),
 ('Gemini and NotebookLM','To explore','google-gemini','','I already pay for Gemini. My next test is to see how much editing a visual draft needs and whether I can trace each claim in a NotebookLM meeting brief back to its source.'),
 ('Vercel','To explore','','V','I’d consider hosting if Relationship Agent needs to run beyond my personal environment. Its AI SDK is a separate question. I’d test it against a specific product need.'),
 ('Comet and Grok','To explore','','','I’d time Comet on a repetitive browser task. For Grok I’d start with a lead from X and check whether a primary source supports it.')]
past=[
 ('GitHub Copilot','Routine review replaced','github-copilot','','I pay $10 a month for Copilot Pro. Routine reviews used up credits quickly, so I moved them to ChatGPT. I’m checking what else I use Copilot for before I decide whether to renew.'),
 ('Wispr Flow','Paid plan canceled','','W','I canceled the paid subscription in November. That was a billing decision. I’m leaving the question of occasional dictation use open.'),
 ('n8n','Deferred','n8n','','A shared document has handled my first cross-platform handoff. I’ll revisit a separate automation tool when I can name a recurring job the current setup cannot handle.'),
 ('Claude Duet','Deferred','claude','','I already have one coordinating assistant. I’d want a distinct responsibility for a second one before adding it.')]
template=(root/'page.html').read_text()
state={str(i):dict(name=names.get(k,tools[k].title),action=act,key=k,routes=rs,use=tools[k].use) for i,(k,rs,x,y,lx,ly,act) in enumerate(stops)}
values={'DEFS':defs(),'MAP':route_map(),'POCKET':pocket(),'OPTIONS':''.join(f'<option value="{r.key}">{r.key} · {r.title}</option>' for r in routes),'JOURNEYS':route_list(),'DIRECTORY':directory(),'BENCH':entries(bench),'PAST':entries(past),'STATIONS':json.dumps(state,ensure_ascii=False),'ROUTES':json.dumps({r.key:{'title':r.title,'goal':r.goal,'decision':r.decision} for r in routes},ensure_ascii=False)}
values['UPDATED'] = updated.isoformat()
values['DATE_LABEL'] = f'{updated:%B} {updated.day}, {updated.year}'
values['ANALYTICS'] = (site/'index.html').read_text().split('<!-- Cloudflare Web Analytics.', 1)[1].split('<script>',1)[1].split('</script>',1)[0].strip()
for key,val in values.items():template=template.replace('@@'+key+'@@',val)
assert '@@' not in template
(site/'toolkit'/'index.html').write_text(template)
