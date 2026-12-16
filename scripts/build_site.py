"""Build a text-only continuation directory. Legal bodies remain in original source shards."""
from pathlib import Path
from html import escape
import hashlib,json
R=Path(__file__).resolve().parents[1]
def load(n):return json.loads((R/n).read_text(encoding='utf-8'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(n,b):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists() or p.read_bytes()!=b:p.write_bytes(b)
def save(n,v):put(n,(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
c=load('content/collections.json');BASE=c['baseURL'];assert BASE=='https://nanalab.kr/world-law-directory-02/'
prefix=(R/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(R/'templates/page-suffix.tpl').read_text(encoding='utf-8')
for n,h in c['templateHashes'].items():assert sha((R/n).read_bytes())==h
def page(title,url,lang,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
languages={'ko':('','법령 추가 수록','이전 포털 목록에 이어지는 추가 수록분입니다. 원문은 출처 저장소에 보존합니다. 국가별 전수수록·현행효력·개별 시행일·검색 색인을 보증하지 않습니다.'),'en':('en/','Additional legal texts','Continuation of the established portal collections. Original bodies remain in their source repositories. No national completeness, current-force, individual commencement or search-indexing guarantee.'),'zh':('zh/','追加法律资料','既有门户目录的追加收录。原文保留在来源存储库。不保证国家完整覆盖、现行效力、个别施行日期或搜索收录。'),'es':('es/','Textos jurídicos adicionales','Continuación de las colecciones existentes. Los originales permanecen en sus repositorios de origen. Sin garantía de cobertura nacional completa, vigencia, fechas individuales o indexación.')}
pages={};allBodies=set();fixed=[]
def referenceLinks(entry):
 d=entry['sourceDescriptor'];return '<p><a href="'+escape(d['immutableReleaseBase'])+'">Verified original source directory</a> · <a href="'+escape(d['catalogURL'])+'">Original source catalog</a> · <a href="'+escape(d['directorySitemapURL'])+'">Original source sitemap</a> · <a href="'+escape(d['publicSourceReviewURL'])+'">Source verification</a></p>'
for entry in c['collections']:
 rel=entry['localReleasePath'];records=entry['records'];assert rel=='collections/'+entry['id']+'/' and len(records)==entry['sourceDescriptor']['sourceBodyPages']
 save(rel+'source-admission.json',entry)
 items=''.join('<li><a href="'+escape(d['canonicalURL'])+'">'+escape(d['title'])+'</a><p class="edition">'+escape(d['sourceIdentifier']+' · '+d['edition']+' · Original English')+'</p><p>'+escape(d['sourceCredit'])+' · <a href="'+escape(d['officialURL'])+'">Official source</a></p></li>' for d in records)
 aliasItems=''.join('<li><a href="'+escape(a['targetCanonicalURL'])+'">'+escape(a['title'])+'</a><p>'+escape(a['navigationLabel'])+'</p><a href="'+escape(a['sourcePage'])+'">Official cross-classification</a></li>' for a in entry['navigationAliases'])
 allBodies.update(x['canonicalURL'] for x in records)
 for lang,(path,title,notice) in languages.items():
  body='<section data-continued-collection="'+escape(entry['id'])+'"><h1>'+escape(entry['title'])+'</h1><p>'+escape(notice)+'</p><p>'+escape(entry['sourceScope'])+'</p>'+referenceLinks(entry)+'<p><a href="'+BASE+path+'">'+escape(title)+'</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p><ol>'+items+'</ol>'
  if aliasItems:body+='<h2>Cross-classified provision</h2><p>One verified body is linked; no duplicate body page is copied.</p><ol>'+aliasItems+'</ol>'
  body+='</section>';n=rel+path+'index.html';pages[n]=page(entry['title'],BASE+rel+path,lang,body);fixed.append(BASE+rel+path)
for lang,(path,title,notice) in languages.items():
 body='<h1>'+escape(title)+'</h1><p class="scope">'+escape(notice)+'</p><ol>'+''.join('<li><a href="'+BASE+e['localReleasePath']+path+'">'+escape(e['title'])+'</a><p>'+str(len(e['records']))+' original source-context body links · '+escape(e['sourceScope'])+'</p>'+referenceLinks(e)+'</li>' for e in c['collections'])+'</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+'license/">Source and reuse</a> · <a href="'+BASE+'privacy/">Privacy</a></p>'
 pages[path+'index.html']=page(title,BASE+path,lang,body)
license='<article><h1>Source and reuse</h1><p>This directory links verified original legal-text releases. It does not import legal bodies, private annotations, agreements or other separately protected works. Official source, edition, source credit and exact source-reuse review remain attached to each collection. Source-hosted material is not automatically licensed. Notes, figures, tables and formulas omitted in source-shard reproductions are marked there at their original positions. Existing original and historical pages remain in their source repositories. This directory is not an official publication or legal advice.</p><ul>'+''.join('<li>'+escape(e['title'])+referenceLinks(e)+'</li>' for e in c['collections'])+'</ul><p>Only factual legal identification and links are reproduced here. Original-source notices govern the linked reproductions. No whole-archive, outside-private-work or international copyright clearance is implied.</p><p><a href="'+BASE+'">Directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages['license/index.html']=page('Source and reuse',BASE+'license/','en',license)
privacy='<article><h1>Privacy</h1><p>This static directory has no input, upload, login, search form or server-side application. It loads the publisher analytics, tag manager, Cloudflare analytics, advertisements and centrally maintained book banner used across the portal. Publisher requests may include page and browser metadata. No legal-query text or user-supplied file content is collected by this directory. Local and unapproved preview hosts have a restrictive guard before publisher scripts.</p><p><a href="'+BASE+'">Directory</a> · <a href="'+BASE+'license/">Source and reuse</a></p></article>'
pages['privacy/index.html']=page('Privacy',BASE+'privacy/','en',privacy)
for n,html in pages.items():put(n,html.encode('utf-8'))
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))
put('sitemap.xml',('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode())
put('robots.txt',('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n').encode())
save('site-manifest.json',{'repository':'world-law-directory-02','pages':{n:sha(v) for n,v in pages.items()},'counts':{'HTMLPages':len(pages),'collections':len(c['collections']),'originalBodyLinks':len(allBodies),'copiedLegalBodyPages':0,'machineTranslatedBodies':0},'scope':'Additional continuation collections, separate from established root aggregate counts. Not national coverage or indexing.'})
protected=load('content/protected-pages.json')
for n,h in protected['files'].items():assert sha((R/n).read_bytes())==h,'Published immutable directory file changed: '+n
sizes=[p.stat().st_size for p in R.rglob('*') if p.is_file() and '.git' not in p.parts];assert sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':len(pages),'bodyLinks':len(allBodies),'newLegalBodyPages':0,'candidateBytes':sum(sizes),'largestFileBytes':max(sizes)}),flush=True)
