"""Write a separate page per language: /el/slug.html, /fr/slug.html, /da/..., /sv/...
Edit only the pages in the root folder. build.py runs this after the home page and the archive."""
import re,os,glob,json,hashlib
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';S='https://frontlinebrief.org/';LL=['en','el','fr','da','sv']
LOC=dict(en='en_GB',el='el_GR',fr='fr_FR',da='da_DK',sv='sv_SE')
HT={'index.html':{'el':('Frontline Brief — Γεωπολιτική, άμυνα και ευρωπαϊκή ασφάλεια','Ανεξάρτητη ανάλυση για τη γεωπολιτική, την άμυνα, την ενέργεια και την ευρωπαϊκή ασφάλεια, από τον Νικόλαο Χουρίδη.'),'fr':('Frontline Brief — Géopolitique, défense et sécurité européenne','Analyse indépendante de la géopolitique, de la défense, de l’énergie et de la sécurité européenne, par Nikolaos Chouridis.'),'da':('Frontline Brief — Geopolitik, forsvar og europæisk sikkerhed','Uafhængig analyse af geopolitik, forsvar, energi og europæisk sikkerhed af Nikolaos Chouridis.'),'sv':('Frontline Brief — Geopolitik, försvar och europeisk säkerhet','Oberoende analys av geopolitik, försvar, energi och europeisk säkerhet av Nikolaos Chouridis.')},
'archive.html':{'el':('Όλα τα άρθρα — Frontline Brief','Αναζήτηση σε όλα τα άρθρα του Frontline Brief με τίτλο, θέμα ή μορφή.'),'fr':('Tous les articles — Frontline Brief','Recherchez tous les articles de Frontline Brief par titre, thème ou format.'),'da':('Alle artikler — Frontline Brief','Søg i alle artikler fra Frontline Brief efter titel, emne eller format.'),'sv':('Alla artiklar — Frontline Brief','Sök bland alla artiklar från Frontline Brief på titel, ämne eller format.')}}
def url(f,l):return S+('' if l=='en' else l+'/')+('' if f=='index.html' else f)
def langs(s,f):
    if f in HT:return LL
    return [l for l in LL if re.search(r"setLang\('%s'"%l,re.sub(r'<script.*?</script>','',s,flags=re.S))]
def alt(f,ls):return '<!--hl-->'+''.join('<link rel="alternate" hreflang="%s" href="%s">'%(l,url(f,l)) for l in ls)+'<link rel="alternate" hreflang="x-default" href="%s">'%url(f,'en')+'<!--/hl-->'
JS='''([l,a])=>{const H=document.querySelector('h1'),T=x=>x?x.textContent.trim().replace(/\\s+/g,' '):'';show(l);
if(a&&H&&!H.id&&!H.dataset.i18n&&!H.closest('.lang-section,.lang-content,.lang-block')){if(a.t)H.textContent=a.t;const sb=document.querySelector('.article-subtitle'),dd=document.querySelector('.meta-date');if(sb&&!sb.id&&a.x)sb.textContent=a.x;if(dd&&!dd.id&&a.d)dd.textContent=a.d}
if(typeof cgo==='function'&&document.querySelectorAll('.cslide').length===5)cgo(['en','el','fr','da','sv'].indexOf(l));
const d=document.documentElement.cloneNode(true),q=s=>d.querySelectorAll(s);
q('.lang-section,.lang-content').forEach(e=>{if(e.id!=='lang-'+l)e.remove()});q('.lang-block,.langimg').forEach(e=>{if(e.dataset.lang!==l)e.remove()});q('.lang-toggle,.langbar,#h-back').forEach(e=>e.remove());
q('[onclick*=setLang]').forEach(e=>e.remove());
const vis=e=>e&&e.offsetParent!==null?e.textContent.trim().replace(/\\s+/g,' '):'';
return {h:d.outerHTML,t:[...document.querySelectorAll('h1')].map(vis).find(x=>x)||'',p:[...document.querySelectorAll('#h-lead,#h-subtitle,.article-subtitle,.standfirst,.lang-section.active p,.lang-block.show p,.abody p')].map(vis).find(x=>x.length>40)||''}}'''
esc=lambda t:t.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;')
def fn(t,name):
    m=re.search(r'function %s\([^)]*\)\s*\{'%name,t)
    if not m:return ''
    i=m.end();n=1
    while n:n+={'{':1,'}':-1}.get(t[i],0);i+=1
    return t[m.start():i]
def script(m):
    t=m[2]
    if 'function setLang' not in t:return m[0]
    if 'function cgo' not in t:return ''
    return '<script>let cIndex=0;'+fn(t,'cgo')+fn(t,'cmove')+'</script>'
def run():
    K=json.load(open(R+'data/langs.json')) if os.path.exists(R+'data/langs.json') else {};M={}
    for p in sorted(glob.glob(R+'*.html')):
        f=os.path.basename(p);s=open(p).read()
        if 'http-equiv="refresh"' in s or 'id="fbh"' not in s:continue
        ls=langs(s,f)
        if len(ls)<2:continue
        M[f]=ls;s2=re.sub(r'<!--hl-->.*?<!--/hl-->','',s,flags=re.S);c=re.search(r'<link rel="canonical"[^>]*>',s2)
        a=alt(f,ls);s2=s2.replace(c[0],c[0]+a,1) if c else re.sub(r'(<title>.*?</title>)',lambda m:m[1]+'<link rel="canonical" href="%s">'%url(f,'en')+a,s2,count=1,flags=re.S)
        if s2!=s:open(p,'w').write(s2)
    ver=hashlib.md5(open(R+'assets/fb.js','rb').read()+open(__file__,'rb').read()).hexdigest();made=0;AR={a['u']:a for a in json.load(open(R+'data/articles.json'))}
    for l in LL[1:]:os.makedirs(R+l,exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch();g=b.new_page();g.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file') and not re.search(r'\.(jpg|png|webp|svg)',r.request.url) else r.abort())
        for f,ls in M.items():
            s=open(R+f).read();k=hashlib.md5((ver+s+(open(R+'assets/home.js').read() if f in HT else '')).encode()).hexdigest()
            if K.get(f)==k and all(os.path.exists(R+l+'/'+f) for l in ls[1:]):continue
            g.goto('file://'+R+f,wait_until='load')
            for l in ls:
                if l=='en':continue
                ar=AR.get(f);o=g.evaluate(JS,[l,{k:ar[k].get(l,'') for k in 'txd'} if ar else None]);h=o['h'];t,d=HT[f][l] if f in HT else ((o['t'] or 'Frontline Brief')+' — Frontline Brief',o['p'])
                if len(d)>165:d=d[:d.rfind(' ',0,160)]+' …'
                h=re.sub(r'(<script(?![^>]*src)[^>]*>)(.*?)</script>',script,h,flags=re.S)
                h=re.sub(r'<html[^>]*>','<html lang="%s" data-pl="%s" data-ls="%s">'%(l,l,' '.join(ls)),h,count=1)
                h=re.sub(r'<title>.*?</title>',lambda m:'<base href="/"><title>'+esc(t)+'</title>',h,count=1,flags=re.S)
                for pat,v in((r'<meta name="description" content="[^"]*"','<meta name="description" content="%s"'%esc(d)),(r'<meta property="og:description" content="[^"]*"','<meta property="og:description" content="%s"'%esc(d)),(r'<meta property="og:title" content="[^"]*"','<meta property="og:title" content="%s"'%esc(t.replace(' — Frontline Brief','') if f not in HT else t)),(r'<meta property="og:url" content="[^"]*"','<meta property="og:url" content="%s"'%url(f,l)),(r'<link rel="canonical"[^>]*>','<link rel="canonical" href="%s"><meta property="og:locale" content="%s">'%(url(f,l),LOC[l]))):h=re.sub(pat,lambda m:v,h,count=1)
                def link(m):
                    u,x=m[1],m[2] or ''
                    if u not in M and not os.path.exists(R+u):return m[0]
                    return 'href="/%s%s%s"'%((l+'/') if l in M.get(u,[]) else '','' if u=='index.html' else u,x)
                h=re.sub(r'href="([\w.-]+\.html)(#[^"]*)?"',link,h);h=re.sub(r'href="#([^"]+)"',lambda m:'href="/%s/%s#%s"'%(l,'' if f=='index.html' else f,m[1]),h)
                open(R+l+'/'+f,'w').write('<!DOCTYPE html>\n'+h);made+=1
            K[f]=k
        g.unroute_all(behavior='ignoreErrors');b.close()
    json.dump(K,open(R+'data/langs.json','w'),indent=0)
    x=open(R+'sitemap.xml').read();E={}
    for m in re.finditer(r'<url>.*?</url>',x,re.S):
        u=re.search(r'<loc>(.*?)</loc>',m[0])[1].replace(S,'') or 'index.html'
        if re.match(r'(el|fr|da|sv)/',u):continue
        E[u]=((re.search(r'<lastmod>(.*?)</lastmod>',m[0]) or [0,''])[1],(re.search(r'<priority>(.*?)</priority>',m[0]) or [0,'0.8'])[1])
    for a in json.load(open(R+'data/articles.json')):
        n=str(a['n']);E.setdefault(a['u'],('%s-%s-%s'%(n[:4],n[4:6],n[6:]),'0.8'))
    o='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    for u,(lm,pr) in E.items():
        if not os.path.exists(R+u) or 'http-equiv="refresh"' in open(R+u).read():continue
        ls=M.get(u,['en']);al=''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>'%(l,url(u,l)) for l in ls) if len(ls)>1 else ''
        for l in ls:o+='  <url><loc>%s</loc>%s<priority>%s</priority>%s</url>\n'%(url(u,l),'<lastmod>%s</lastmod>'%lm if lm else '',pr,al)
    open(R+'sitemap.xml','w').write(o+'</urlset>\n');print('language pages written:',made,'of',sum(len(v)-1 for v in M.values()),'; sitemap urls:',o.count('<loc>'));return M
if __name__=='__main__':run()
