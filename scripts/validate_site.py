"""Validate directory outputs against exact original-source catalog bytes, not copied bodies."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
from urllib.parse import urljoin,urlsplit,unquote
import hashlib,json,re,sys,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
def load(n):return json.loads((R/n).read_text(encoding='utf-8'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
c=load('content/collections.json');m=load('site-manifest.json');BASE=c['baseURL'];assert c['repository']=='world-law-directory-02' and BASE=='https://nanalab.kr/world-law-directory-02/'
assert len(sys.argv)>=2,'Supply every exact verified original-source checkout required by the collections'
sources={}
for arg in sys.argv[1:]:
 root=Path(arg).resolve();repo=json.loads((root/'content/documents.json').read_text(encoding='utf-8'))['repository'];assert repo not in sources;sources[repo]=root
allowed=set();count=0
for e in c['collections']:
 d=e['sourceDescriptor'];S=sources[d['sourceRepository']];raw=(S/d['catalogPath']).read_bytes();assert sha(raw)==d['catalogSHA256'] and len(raw)==d['catalogBytes'];source=json.loads(raw);docs=source['documents'];assert len(docs)==d['sourceBodyPages']
 expected=[{'id':x['id'],'title':x['title'],'sourceIdentifier':x['sourceIdentifier'],'canonicalURL':x['canonicalUrl'],'officialURL':x['sourcePage'],'sourceCredit':x['sourceCredit'],'edition':x['revisionIdentifier'],'retainedBodySHA256':x['retainedStatutoryBodySha256'],'sourceXMLSHA256':x['sourceSha256'],'language':x['documentLanguage'],'partialText':x['officialSourceExcerpt']} for x in docs]
 assert e['records']==expected and len({x['id'] for x in expected})==len(expected)
 assert d['sourceCommit']==c['admissionPins'][e['id']]['sourceCommit'] and len(d['sourceCommit'])==40 and re.fullmatch('[0-9a-f]{40}',d['sourceCommit'])
 assert sha((S/e['sourceReleasePath']/'sitemap.xml').read_bytes())==d['sourceSitemapSHA256']
 review=(S/e['sourceReleasePath']/'source-review.json').read_bytes();assert sha(review)==d['publicSourceReviewSHA256'];assert json.loads(review)['passed']
 if e['country']=='GB':
  assert d['sourceFamily']=='UK-CLML'
  if e['id'] in ['ukpga-2020-20261217','ukpga-2021-20261217','ukpga-2022-20261217','ukpga-2023-20261217']:
   assert d['sourceRepository']=='world-law-uk-02' and d['sourceBaseURL']=='https://nanalab.kr/world-law-uk-02/'
  else:
   assert d['sourceRepository']=='world-law-uk' and d['sourceBaseURL']=='https://nanalab.kr/world-law-uk/'
  assert json.loads(review)['sourceFamily']=='UK-CLML' and json.loads(review)['country']=='GB'
  assert not json.loads(review)['rightsEditionScope']['publicDomain'] and json.loads(review)['rightsEditionScope']['positiveLicence'].startswith('Open Government Licence v3.0')
  if e['id']=='ukpga-2020-20261217':
   assert json.loads(review)['sourceYear']==2020 and json.loads(review)['sourceBodyPages']==1270
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2020/') for x in expected)
  elif e['id']=='ukpga-2021-20261217':
   assert json.loads(review)['sourceYear']==2021 and json.loads(review)['sourceBodyPages']==1204
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2021/') for x in expected)
  elif e['id']=='ukpga-2022-20261217':
   assert json.loads(review)['sourceYear']==2022 and json.loads(review)['sourceBodyPages']==1919
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2022/') for x in expected)
  elif e['id']=='ukpga-2023-20261217':
   assert json.loads(review)['sourceYear']==2023 and json.loads(review)['sourceBodyPages']==2530
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2023/') for x in expected)
  elif e['id']=='ukpga-2024-20261217':
   assert json.loads(review)['sourceYear']==2024 and json.loads(review)['sourceBodyPages']==986
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2024/') for x in expected)
  elif e['id']=='ukpga-2025-20261217':
   assert json.loads(review)['sourceYear']==2025 and json.loads(review)['sourceBodyPages']==1377
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2025/') for x in expected)
  else:
   assert e['id']=='ukpga-2026-20261217'
   assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://www.legislation.gov.uk/ukpga/2026/') for x in expected)

 else:
  assert all(x['language']=='en' and x['canonicalURL'].startswith(d['sourceBaseURL']+'world-laws/') and x['officialURL'].startswith('https://uscode.house.gov/') for x in expected)

 assert d['exactPagesVerified'] and d['allPublicSourceEntitiesMatched'] and d['sourceOriginalsOrHistoryRemoved']==False
 assert e['navigationAliases']==json.loads((S/e['sourceReleasePath']/'release-info.json').read_bytes())['navigationAliases']
 assert load(e['localReleasePath']+'source-admission.json')==e
 allowed.update(x['canonicalURL'] for x in expected);count+=len(expected)
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canons=[];self.robots=[];self.forms=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t in ['a','link','script','iframe'] and (a.get('href') or a.get('src')):self.links.append(a.get('href') or a.get('src'))
  if t=='link' and a.get('rel')=='canonical':self.canons.append(a.get('href'))
  if t=='meta' and (a.get('name','').lower()=='robots' or a.get('http-equiv','').lower()=='refresh'):self.robots.append(a)
  if t in ['form','input','textarea','img','picture','object','embed','video','audio','canvas']:self.forms.append(t)
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
assert set(m['pages'])=={p.relative_to(R).as_posix() for p in R.rglob('*.html')}
parsed={};links=0
for n,digest in m['pages'].items():
 raw=(R/n).read_bytes();assert sha(raw)==digest;text=raw.decode();p=Page();p.feed(text);p.close();parsed[n]=p
 assert p.canons==[canonical(n)] and not p.robots and not p.forms
 assert '<div class="us-structured-source"' not in text and 'data-us-renderer=' not in text
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','googletagmanager.com/ns.html?id=GTM-NV2WWQXB','data-nana-local-guard','https://nanalab.kr/apps/']:assert token in text,(n,token)
 assert re.search(r'<noscript\b[^>]*>\s*<iframe',text) and text.index('data-nana-local-guard')<text.index('src="') and "location.protocol==='file:'" in text
 for u in p.links:
  absolute=urljoin(canonical(n),u)
  if absolute.startswith(BASE):
   name=unquote(urlsplit(absolute).path[len(urlsplit(BASE).path):]);name+='index.html' if not name or name.endswith('/') else '';assert (R/name).is_file(),(n,name);links+=1
for e in c['collections']:
 for path in ['','en/','zh/','es/']:
  p=parsed[e['localReleasePath']+path+'index.html']
  text=(R/e['localReleasePath']/path/'index.html').read_text(encoding='utf-8')
  for r in e['records']:
   assert p.links.count(r['canonicalURL'])==(2 if any(a['targetCanonicalURL']==r['canonicalURL'] for a in e['navigationAliases']) else 1)
   for token in [r['title'],r['sourceCredit'],r['sourceIdentifier'],r['edition']]:assert escape(token) in text
  assert parsed[path+'index.html'].links.count(BASE+e['localReleasePath']+path)==1
urls=[x.text for x in ET.parse(R/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')];assert len(urls)==len(set(urls))==len(m['pages']) and set(urls)=={canonical(n) for n in m['pages']}
assert 'User-agent: *\nAllow: /' in (R/'robots.txt').read_text() and BASE+'sitemap.xml' in (R/'robots.txt').read_text()
assert m['counts']['originalBodyLinks']==len(allowed)==count and m['counts']['copiedLegalBodyPages']==0
for n,h in load('content/protected-pages.json')['files'].items():assert sha((R/n).read_bytes())==h
sizes=[p.stat().st_size for p in R.rglob('*') if p.is_file() and '.git' not in p.parts];assert sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'passed':True,'allHTML':len(m['pages']),'originalBodyLinks':count,'copiedLegalBodies':0,'allPublisherIntegrationsNoscriptLocalGuardAndBookBanner':True,'localLinks':links,'candidateBytes':sum(sizes),'largestFileBytes':max(sizes),'sourceCatalogBindingsMatched':True}),flush=True)
