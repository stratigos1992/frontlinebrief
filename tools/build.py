"""Rebuild the home page, the archive and the shared data from data/articles.json.
To publish an article: add its page, put its entry in data/articles.json (newest first) and run: python3 tools/build.py"""
import json,re,os,hashlib,sys
from PIL import Image
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
A=json.load(open(R+'data/articles.json'))
A=[a for _,a in sorted(enumerate(A),key=lambda z:(-z[1]['n'],z[0]))]
GUIDES=['montreux-convention-turkish-straits-explainer.html','territorial-waters-eez-continental-shelf-explainer.html','nato-article-5-article-4-explainer.html','what-is-grey-zone-warfare-explainer.html']
CA=['strategic-affairs','defence-policy','eastern-mediterranean','geo-economics','cybersecurity']
sys.path.insert(0,R+'tools');import langs
LEAD=''  # slug of a fixed lead story, or empty for the newest
for a in A:
    assert os.path.exists(R+a['u']),a['u'];a['p']='';a['l']=langs.langs(open(R+a['u']).read(),a['u'])
used=set(GUIDES);mon=next(a for a in A if a['k']=='MONITOR');used.add(mon['u'])
def take(f,n):
    r=[a for a in A if a['u'] not in used and f(a)][:n];used.update(a['u'] for a in r);return r
lead=take(lambda a:a['u']==LEAD if LEAD else a['k']=='BREAKING NEWS' and a['n']>=A[0]['n']-1 or a is A[0],1)[0]
three=take(lambda a:1,3);ana=take(lambda a:1,4);sec=[[i,take(lambda a:a['c']==CA[i],5)] for i in(2,1,3)]
pics=[lead]+three+ana+[s[1][0] for s in sec]
for c in CA:pics+=[a for a in A if a['c']==c and a['g'] and a not in pics][:max(0,4-sum(a['c']==c for a in pics))]
os.makedirs(R+'assets/thumbs',exist_ok=True)
for a in pics:
    w=1100 if a is lead else 640;a['p']=re.sub(r'.*/|\.\w+$','',a['g'])+('-l' if a is lead else '')+'.jpg'
    if not os.path.exists(R+'assets/thumbs/'+a['p']):
        im=Image.open(R+a['g']).convert('RGB');im.thumbnail((w,w));im.save(R+'assets/thumbs/'+a['p'],quality=82)
S=lambda a:{**{k:a[k] for k in('u','k','c','p','t','d')},**({'l':a['l']} if len(a['l'])<5 else {})}
F=lambda a:{**S(a),'x':a['x']}
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
gu=[next(a for a in A if a['u']==u) for u in GUIDES]
open(R+'assets/home.js','w').write('window.HOME='+J({'lead':F(lead),'three':[F(a) for a in three],'ana':[S(a) for a in ana],'mon':S(mon),'sec':[[i,[S(a) for a in r]] for i,r in sec],'gu':[S(a) for a in gu],'all':[S(a) for a in pics]})+';\n')
open(R+'assets/articles.js','w').write('const ALL=[\n'+',\n'.join(J(F(a)) for a in A)+'];\n')
V=hashlib.md5(b''.join(open(R+'assets/'+x,'rb').read() for x in('fb.css','fb.js','home.js','articles.js'))).hexdigest()[:8]
with sync_playwright() as p:
    b=p.chromium.launch()
    for n in('home','archive'):
        t=open(R+'tools/%s.tpl.html'%n).read().replace('__V__',V);o=R+('index' if n=='home' else n)+'.html';open(o,'w').write(t)
        g=b.new_page();g.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file') else r.abort());g.goto('file://'+o)
        h=g.evaluate("()=>Object.fromEntries(['#fbh','#m','#fbf','.ar'].map(s=>[s,document.querySelector(s)?.innerHTML]))")
        for a,z in(('<header id="fbh">','#fbh'),('<main id="m">','#m'),('<footer id="fbf">','#fbf')):
            if h[z]:t=t.replace(a,a+h[z])
        if h['.ar']:t=re.sub(r'(<main class="xw ar">).*?(</main>)',lambda m:m[1]+h['.ar']+m[2],t,flags=re.S)
        open(o,'w').write(t)
open(R+'data/chrome.json','w').write(json.dumps({'h':h['#fbh'],'f':h['#fbf'],'v':V}))
print('built',len(A),'articles; lead:',lead['u'],'version',V)
langs.run()
