"""Build SEO metadata and localized summaries. Publish only site files, not .github."""
from pathlib import Path
import json,re,html,subprocess,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
BASE='https://www.ai007.agency/'
DATA=json.loads((ROOT/'.github/seo-data.json').read_text())
LANGS={'ru':'','en':'en.html','fr':'fr.html','es':'es.html','zh':'zh.html'}
LOCALES={'ru':'ru_RU','en':'en_US','fr':'fr_FR','es':'es_ES','zh':'zh_CN'}
def esc(s): return html.escape(s,quote=True)
def alternates():return '\n'.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{v}">' for k,v in {**LANGS,'x-default':''}.items())
def schema(lang,title,desc,services):
 return {'@context':'https://schema.org','@graph':[
 {'@type':'Organization','@id':BASE+'#organization','name':'AI007','legalName':'ООО «АИ007»','url':BASE,'logo':BASE+'logo.png','email':'hello@ai007.agency','telephone':'+79852656960','sameAs':['https://t.me/ai007_agent']},
 {'@type':'WebSite','@id':BASE+'#website','url':BASE,'name':'AI007','publisher':{'@id':BASE+'#organization'},'inLanguage':list(LANGS)},
 {'@type':'WebPage','@id':BASE+LANGS[lang]+'#page','url':BASE+LANGS[lang],'name':title,'description':desc,'inLanguage':lang,'isPartOf':{'@id':BASE+'#website'},'about':{'@id':BASE+'#organization'}},
 *[{'@type':'Service','@id':BASE+LANGS[lang]+'#service-'+str(i),'name':name,'description':text,'provider':{'@id':BASE+'#organization'},'url':BASE+LANGS[lang]} for i,(name,text) in enumerate(services)]
 ]}
def metadata(lang,title,desc,services):
 url=BASE+LANGS[lang]
 return '\n'.join(['<script defer src="/analytics.js"></script>',alternates(),'<meta name="yandex-verification" content="cbf830d660ee853b">',f'<meta property="og:type" content="website"><meta property="og:site_name" content="AI007"><meta property="og:locale" content="{LOCALES[lang]}">',f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">',f'<meta property="og:image" content="{BASE}og-image.png"><meta property="og:image:alt" content="AI007"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{BASE}og-image.png">','<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">','<script type="application/ld+json">'+json.dumps(schema(lang,title,desc,services),ensure_ascii=False).replace('</','<\\/')+'</script>'])
def language_nav(label='Язык'):
 return '<nav class="seo-languages" aria-label="'+label+'">'+' · '.join(f'<a href="/{v}" lang="{k}" hreflang="{k}">{k.upper()}</a>' for k,v in LANGS.items())+'</nav>'
def patch_main(s):
 if '<head>' not in s:
  s=re.sub(r'(<html\b[^>]*>)',r'\1<head>',s,count=1)
 if '</head>' not in s:s=s.replace('<body','</head><body',1)
 if '</body>' not in s:s+='</body></html>'
 s=re.sub(r'<!-- seo:start -->.*?<!-- seo:end -->','',s,flags=re.S)
 title=html.unescape(re.search(r'<title>(.*?)</title>',s).group(1));desc=html.unescape(re.search(r'<meta name="?description"? content="([^"]*)"',s).group(1))
 services=[('Автоматизация бизнеса и ИИ-агенты',desc)]
 s=s.replace('</head>','<!-- seo:start -->'+metadata('ru',title,desc,services)+'<style>.seo-languages{font:13px/1.6 system-ui;text-align:center;padding:18px;color:#756e80}.seo-languages a{color:inherit;text-decoration:underline;text-underline-offset:3px}</style><!-- seo:end --></head>',1)
 s=re.sub(r'<!-- seo-languages:start -->.*?<!-- seo-languages:end -->','',s,flags=re.S)
 # Outside the React root so links remain available before and after hydration.
 s=s.replace('</body>','<!-- seo-languages:start -->'+language_nav()+'<!-- seo-languages:end --></body>',1)
 return s
CSS='''*{box-sizing:border-box}body{margin:0;background:#f7f6f2;color:#292724;font:16px/1.6 system-ui,sans-serif}a{color:#7353b5;text-underline-offset:4px}header,main,footer{max-width:1080px;margin:auto;padding:24px}header{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap}header img{width:100px;height:auto}h1{font-size:clamp(32px,5vw,56px);line-height:1.15;letter-spacing:-.03em}h2{font-size:28px;line-height:1.3}h3{font-size:19px;margin:0 0 8px}p{color:#625c69;margin:8px 0 22px}.hero{max-width:760px;padding:48px 0 64px}.hero p{font-size:19px}.cta{display:inline-block;background:#7353b5;color:white;border-radius:12px;padding:12px 22px;text-decoration:none}section{margin-bottom:64px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}.steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}.step-number{color:#7353b5;font-size:13px}article{border-top:1px solid #e3dde7;padding-top:20px}details{border-bottom:1px solid #e3dde7;padding:18px 0}summary{cursor:pointer;font-weight:600}details p{margin:14px 0 0}footer{border-top:1px solid #e3dde7}.contacts{display:flex;gap:24px;flex-wrap:wrap}.seo-languages{font-size:13px}@media(max-width:650px){.grid,.steps{grid-template-columns:1fr}.hero{padding:24px 0 40px}header,main,footer{padding:20px}section{margin-bottom:44px}}'''
def translated(lang,d):
 def grid(rows):return '<div class="grid">'+''.join('<article><h3>'+esc(a)+'</h3><p>'+esc(b)+'</p></article>' for a,b in rows)+'</div>'
 steps='<div class="steps">'+''.join(f'<article><span class="step-number">0{i+1}</span><h3>{esc(a)}</h3><p>{esc(b)}</p></article>' for i,(a,b) in enumerate(d['steps']))+'</div>'
 faq=''.join('<details><summary>'+esc(q)+'</summary><p>'+esc(a)+'</p></details>' for q,a in d['faq'])
 body=f'<header><a href="/{LANGS[lang]}" aria-label="AI007"><img src="/logo.png" alt="AI007"></a>{language_nav(d["language"])}</header><main><section class="hero"><h1>{esc(d["heading"])}</h1><p>{esc(d["intro"])}</p><a class="cta" href="#contacts">{esc(d["contact"])}</a></section>'
 for heading,content in [(d['servicesTitle'],grid(d['services'])),(d['systemsTitle'],'<p>'+esc(d['systemsText'])+'</p>'),(d['processTitle'],steps),(d['solutionsTitle'],grid(d['solutions'])),(d['faqTitle'],faq)]:body+='<section><h2>'+esc(heading)+'</h2>'+content+'</section>'
 body+=f'<section id="contacts"><h2>{esc(d["contactTitle"])}</h2><div class="contacts"><a href="mailto:hello@ai007.agency">hello@ai007.agency</a><a href="https://t.me/ai007_agent">Telegram ↗</a><a href="tel:+79852656960">+7 985 265-69-60</a></div></section></main><footer>AI007 · ООО «АИ007» · ИНН 9705262121</footer>'
 return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(d["title"])}</title><meta name="description" content="{esc(d["description"])}"><meta name="robots" content="index,follow"><link rel="canonical" href="{BASE}{LANGS[lang]}">'+metadata(lang,d['title'],d['description'],d['services']+d['solutions'])+'<style>'+CSS+'</style></head><body>'+body+'</body></html>\n'
def build():
 p=ROOT/'index.html';s=patch_main(p.read_text());p.write_text(s)
 for lang,d in DATA.items():(ROOT/LANGS[lang]).write_text(translated(lang,d))
 desc=html.unescape(re.search(r'<meta name="?description"? content="([^"]*)"',s).group(1))
 (ROOT/'llms.txt').write_text('# AI007\n\n> '+desc+'\n\n## Страницы\n'+''.join(f'- [{k.upper()}]({BASE}{v}): '+('Основная страница: направления, системы, этапы, вопросы и контакты.' if k=='ru' else DATA[k]['description'])+'\n' for k,v in LANGS.items())+'\n## Контакты\n- [Почта](mailto:hello@ai007.agency)\n- [Telegram](https://t.me/ai007_agent)\n- Телефон: +7 985 265-69-60\n\nПодробности услуг и условия — на соответствующих страницах. Состав интеграций, сроки и стоимость определяются для конкретного процесса.\n')
 # Hash rendered page bodies. Metadata-only changes do not refresh lastmod.
 state_path=ROOT/'.github/seo-state.json';state=json.loads(state_path.read_text()) if state_path.exists() else {}
 import hashlib,datetime
 today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
 ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);root=ET.Element('{'+ns+'}urlset')
 for lang,file in LANGS.items():
  file=file or 'index.html';body=re.search(r'<body\b[^>]*>(.*?)</body>',(ROOT/file).read_text(),re.S).group(1)
  digest=hashlib.sha256(body.encode()).hexdigest();prev=state.get(file,{})
  date=prev.get('lastmod') if prev.get('sha256')==digest else today
  state[file]={'sha256':digest,'lastmod':date}
  node=ET.SubElement(root,'{'+ns+'}url');ET.SubElement(node,'{'+ns+'}loc').text=BASE+LANGS[lang];ET.SubElement(node,'{'+ns+'}lastmod').text=date
 state_path.write_text(json.dumps(state,indent=2)+'\n');ET.indent(root);ET.ElementTree(root).write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
if __name__=='__main__':build()
