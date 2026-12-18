import json, os, re, time, uuid, threading, urllib.request, urllib.error, sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT=Path(__file__).resolve().parent
WORK=ROOT/'workspace'; DATA=ROOT/'data'; DB=DATA/'astra_kagura.db'
MODEL=os.getenv('ASTRA_MODEL','qwen3.5:4b'); OLLAMA=os.getenv('OLLAMA_URL','http://127.0.0.1:11434')
COMFY=os.getenv('COMFY_URL','http://127.0.0.1:8188')
SKILL_ROOT=Path(os.getenv('ASTRA_SKILLS_PATH',r'E:\skill'))
LOCK=threading.RLock(); EVENTS=[]; ACTIVE={}
CHARACTERS={
'Leo':'young adult male captain; sandy-brown hair; white peaked cap with black visor and small gold emblem; dark navy double-breasted uniform, gold trim, epaulettes and medals; black belt with gold buckle, navy trousers and black boots; adult proportions, never chibi.',
'Valeria':'Leo’s adult sister; confident and expressive; practical navy-and-cream space-service uniform with restrained gold details; same retro cel-anime linework and adult proportions.',
'Miro':'crew specialist; lean adult build; expressive face; practical retro-futurist shipboard workwear; consistent 1990s cel-anime design.',
'Dr. Pip':'small eccentric medical officer; distinctive silhouette and expressive eyes; retro-futurist medical coat and compact tools; retain established proportions and recognizable face.',
'Zira':'adult alien crew member; elegant distinctive silhouette; expressive eyes; practical ship uniform; keep species features consistent between shots.',
'Puff':'small round fluffy alien companion; clear readable silhouette; expressive face; same hand-painted cel shading.',
'Gass':'large muscular rat-like scavenger; broad build, rugged practical gear, unexpectedly polite manner; not horror, keep comedic appeal.',
'Raven':'new adult fighter pilot; sharp confident expression; dark auburn short hair, flight jacket over navy flight suit, muted burgundy accents; same retro cel shading.',
'Kiro':'new compact maintenance android; rounded utilitarian body, cream enamel panels, teal status lights, expressive digital face; friendly and slightly clumsy.',
'Brakka':'new large broad-shouldered alien ex-mercenary; warm brown/olive skin, worn but clean work vest, gentle eyes; imposing silhouette with polite demeanor.',
'Nami':'new adult military medic; straight dark hair tied back, calm focused expression, pale medical jacket over navy uniform, subtle mint accents.',
'Vex':'new adult alien smuggler; slim build, asymmetrical coat, layered practical accessories, sly but charming expression; no faction insignia.'}
CAST_REGISTRY=json.loads((ROOT/'characters'/'KAGURA7_CAST_REGISTRY.json').read_text(encoding='utf-8'))
CAST_RULES='''CAST RULES: CORE characters are permanent and must not be replaced or casually redesigned. RECURRING characters return across episodes when useful. EPISODIC_TEMPLATES are optional one-episode guest archetypes, not fixed canon characters; create fresh names and designs from them as needed. Lord Varkon is the permanent recurring comic nemesis; Yorgan is his recurring warm-hearted right-hand companion. Do not remove or casually redesign them. Other ANTAGONISTS may be story-specific unless explicitly promoted to recurring. Keep all characters in the same late-1980s/1990s hand-drawn cel-anime aesthetic. Avoid ethnic slurs or demeaning national caricatures; humor should target behavior, bargaining, bureaucracy, favoritism and situations.'''
AGENTS=[('Anime Director','Coordinates episode structure, tone, pacing, scene goals and deliverables.'),('Script Writer','Writes screenplay, English dialogue, comedy beats and emotional turns.'),('Storyboard Artist','Creates numbered shots with framing, composition, action and timing.'),('Character Designer','Maintains existing cast and designs new cast consistently.'),('Layout & Camera Director','Defines backgrounds, staging, lens language and camera movement.'),('Animation Director','Defines key poses, timing, spacing, holds and 24/30 fps plans.'),('Voice & Audio Director','Creates voice direction, music cues, SFX and mix notes.'),('ComfyUI Prompt Artist','Creates detailed image/video prompts for local ComfyUI; does not claim to render.'),('Continuity & QC','Checks character, costume, prop, location and story continuity.')]
DOCS={'Anime Director':'01_EPISODE_PLAN.md','Script Writer':'02_SCRIPT.md','Storyboard Artist':'03_STORYBOARD.md','Character Designer':'04_CHARACTER_BIBLE.md','Layout & Camera Director':'05_LAYOUT_CAMERA.md','Animation Director':'06_ANIMATION_PLAN.md','Voice & Audio Director':'07_AUDIO_PLAN.md','ComfyUI Prompt Artist':'08_GENERATION_PROMPTS.md','Continuity & QC':'09_CONTINUITY_QC.md'}
STYLE='Visual bible: retro late-1980s/1990s hand-drawn Japanese cel anime; clean confident ink outlines, hand-painted backgrounds, restrained cel shadows, warm cinematic lighting, expressive adult character acting, consistent model sheets and proportions. Space-western military farce; 60% character comedy, 25% adventure/action, 15% sincere emotion. Avoid photorealism, 3D render look, chibi proportions, modern glossy anime, random costume changes, logos and faction insignia. All spoken dialogue and production prompts must be in English.'

def initdb():
 DATA.mkdir(exist_ok=True)
 with sqlite3.connect(DB) as c:c.execute('CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,name TEXT,prompt TEXT,status TEXT,path TEXT,created REAL)')
def emit(pid,agent,status,message,detail=''):
 e={'time':time.time(),'project_id':pid,'agent':agent,'status':status,'message':message,'detail':detail}
 with LOCK: EVENTS.append(e); del EVENTS[:-2000]
def http_json(url, payload=None, timeout=180):
 data=None if payload is None else json.dumps(payload).encode()
 req=urllib.request.Request(url,data=data,headers={'Content-Type':'application/json'} if data else {})
 with urllib.request.urlopen(req,timeout=timeout) as r:return json.loads(r.read())
def health():
 tags=http_json(OLLAMA+'/api/tags',timeout=8); models=[m['name'] for m in tags.get('models',[])]
 return {'ok':any(x.split(':')[0]==MODEL.split(':')[0] for x in models),'model':MODEL,'installed':models,'comfyui':comfy_health(),'skills':skill_stats()}
def comfy_health():
 try:
  x=http_json(COMFY+'/system_stats',timeout=3);return {'online':True,'detail':'ComfyUI conectat'}
 except Exception:return {'online':False,'detail':'ComfyUI offline sau indisponibil'}
def scan_skills():
 found=[]
 if not SKILL_ROOT.exists() or not SKILL_ROOT.is_dir():return found
 try:
  # Skill collection is a directory of individual skill folders. Search all
  # nested levels and accept SKILL.md regardless of filename casing.
  for p in SKILL_ROOT.rglob('*'):
   if not p.is_file() or p.name.lower()!='skill.md':
    continue
   try:
    txt=p.read_text(encoding='utf-8-sig',errors='replace')
    found.append({'name':p.parent.name,'path':str(p),'text':txt[:6500]})
   except (OSError, PermissionError):
    continue
   if len(found)>=2000:break
 except (OSError, PermissionError):
  pass
 return found
def skill_stats():
 a=scan_skills();return {'root':str(SKILL_ROOT),'count':len(a),'available':SKILL_ROOT.exists()}
def relevant_skills(agent, prompt, skills):
 terms=set(re.findall(r'[a-z0-9]{4,}',(agent+' '+prompt).lower()))
 ranked=[]
 for s in skills:
  words=set(re.findall(r'[a-z0-9]{4,}',(s['name']+' '+s['text'][:2500]).lower()))
  score=len(terms&words)
  if any(k in s['name'].lower() for k in ['anime','storyboard','character','animation','audio','comfyui','director','continuity']):score+=3
  if score:ranked.append((score,s))
 ranked.sort(key=lambda x:x[0],reverse=True)
 return '\n\n'.join('### SKILL: '+s['name']+'\n'+s['text'] for _,s in ranked[:3])[:10000]
def ask(system,user,timeout=300):
 d=http_json(OLLAMA+'/api/chat',{'model':MODEL,'stream':False,'messages':[{'role':'system','content':system},{'role':'user','content':user}],'options':{'temperature':0.35,'num_ctx':8192,'num_predict':3500}},timeout)
 return d.get('message',{}).get('content','').strip()
def produce(pid,prompt):
 project=None; skills=scan_skills()
 try:
  safe=re.sub(r'[^A-Za-z0-9_-]+','_',prompt[:38]).strip('_') or 'KAGURA7_EPISODE'
  project=WORK/(safe+'_'+pid[:6]);project.mkdir(parents=True,exist_ok=True)
  (project/'REQUEST.md').write_text(prompt,encoding='utf-8')
  (project/'VISUAL_BIBLE.md').write_text(STYLE+'\n\n'+json.dumps(CHARACTERS,ensure_ascii=False,indent=2),encoding='utf-8')
  (project/'CHARACTERS.json').write_text(json.dumps(CAST_REGISTRY,ensure_ascii=False,indent=2),encoding='utf-8')
  with LOCK:ACTIVE[pid]={'status':'running','path':str(project)}
  emit(pid,'Anime Director','working','Construiește structura episodului și distribuția scenelor.')
  director_system='You are the showrunner of KAGURA-7. Return a concise production plan in Markdown, not JSON. Preserve canon, tone and visual bible. '+STYLE
  plan=ask(director_system,'PROJECT REQUEST:\n'+prompt+'\n\nCANON CHARACTERS:\n'+json.dumps(CAST_REGISTRY,ensure_ascii=False)+'\n\n'+CAST_RULES+'\n\nCreate episode title, logline, act structure, scene list, target duration and production risks. '+relevant_skills('Anime Director',prompt,skills))
  (project/DOCS['Anime Director']).write_text(plan,encoding='utf-8');emit(pid,'Anime Director','done','Planul episodului este gata.')
  for agent,role in AGENTS[1:]:
   emit(pid,agent,'working','Lucrează la '+DOCS[agent])
   skill=relevant_skills(agent,prompt,skills)
   system=f'You are the {agent} for KAGURA-7. {role}\n{STYLE}\n{CAST_RULES}\nPreserve established canon. Do not invent changes to existing characters. All dialogue and prompts in English. Return a complete useful Markdown production document.'
   user=f'EPISODE REQUEST:\n{prompt}\n\nEPISODE PLAN:\n{plan}\n\nCHARACTER BIBLE:\n{json.dumps(CAST_REGISTRY,ensure_ascii=False)}\n\n{CAST_RULES}\n\nRELEVANT SKILLS:\n{skill}\n\nCreate {DOCS[agent]}. Be concrete, production-ready and consistent.'
   out=ask(system,user)
   if not out:raise RuntimeError(agent+' returned empty output')
   (project/DOCS[agent]).write_text(out,encoding='utf-8')
   emit(pid,agent,'done',DOCS[agent]+' finalizat.',str(project/DOCS[agent]))
  qc=ask('You are a strict animation production continuity supervisor. Return a concise Markdown QC report. '+STYLE,'Review these production documents for contradictions, missing shots, inconsistent costumes/characters, unclear timing and prompt omissions.\n\n'+ '\n'.join((project/n).read_text(encoding='utf-8')[:4500] for n in DOCS.values()),timeout=180)
  (project/'10_FINAL_QC.md').write_text(qc,encoding='utf-8')
  status='completed' if all((project/n).exists() and (project/n).stat().st_size>100 for n in DOCS.values()) else 'partial'
  report={'project':str(project),'status':status,'agents':len(AGENTS),'skills_found':len(skills),'comfyui':comfy_health(),'deliverables':list(DOCS.values())+['10_FINAL_QC.md','VISUAL_BIBLE.md','CHARACTERS.json']}
  (project/'PRODUCTION_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
  with sqlite3.connect(DB) as c:c.execute('INSERT OR REPLACE INTO projects VALUES(?,?,?,?,?,?)',(pid,safe,prompt,status,str(project),time.time()))
  emit(pid,'Production QC','done' if status=='completed' else 'warning','Pachetul de producție este gata.' if status=='completed' else 'Unele livrabile sunt incomplete.',str(project))
  with LOCK:ACTIVE[pid]['status']=status
 except Exception as e:
  emit(pid,'ASTRA','error','Producția s-a oprit.',str(e))
  with LOCK:ACTIVE.setdefault(pid,{})['status']='error'

HTML=(ROOT/'index.html').read_text(encoding='utf-8')
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def sendj(self,code,obj):
  b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urlparse(self.path);q=parse_qs(u.query)
  if u.path=='/':
   b=HTML.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
  elif u.path=='/api/health':
   try:self.sendj(200,health())
   except Exception as e:self.sendj(503,{'ok':False,'model':MODEL,'error':str(e),'skills':skill_stats(),'comfyui':comfy_health()})
  elif u.path=='/api/events':
   pid=q.get('id',[''])[0];after=float(q.get('after',['0'])[0])
   with LOCK:ev=[x for x in EVENTS if x['project_id']==pid and x['time']>after];st=ACTIVE.get(pid,{}).get('status','running')
   self.sendj(200,{'events':ev,'status':st})
  elif u.path=='/api/projects':
   with sqlite3.connect(DB) as c:rows=c.execute('SELECT id,name,status,path FROM projects ORDER BY created DESC').fetchall()
   self.sendj(200,[{'id':a,'name':b,'status':c,'path':d} for a,b,c,d in rows])
  elif u.path=='/api/skills':self.sendj(200,skill_stats())
  elif u.path=='/api/cast':self.sendj(200,CAST_REGISTRY)
  else:self.sendj(404,{'error':'Not found'})
 def do_POST(self):
  if self.path!='/api/produce':return self.sendj(404,{'error':'Not found'})
  try:
   d=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))));prompt=str(d.get('prompt','')).strip()
   if not prompt:return self.sendj(400,{'error':'Scrie promptul episodului.'})
   h=health()
   if not h['ok']:return self.sendj(503,{'error':'Modelul Ollama nu este disponibil: '+MODEL,'health':h})
   pid=uuid.uuid4().hex
   with LOCK:ACTIVE[pid]={'status':'running'}
   threading.Thread(target=produce,args=(pid,prompt),daemon=True).start();self.sendj(202,{'project_id':pid,'status':'running'})
  except Exception as e:self.sendj(503,{'error':str(e)})
if __name__=='__main__':
 initdb();WORK.mkdir(exist_ok=True)
 print(f'ASTRA STUDIO V4.7 la http://127.0.0.1:8765 | model={MODEL} | skills={skill_stats()["count"]}')
 ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
