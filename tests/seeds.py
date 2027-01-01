# The phone page and the website are separate files, so both are tested. Seeds by session length: three groups, a remembered seed in each, resting seedlings, the widget, and larger trees for long sessions.
import os,shutil,re,asyncio,json,datetime,sys
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py"),encoding="utf8").read(),re.S).group(1)
def ready(page,tmp):
    src=open(page,encoding="utf8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");k=src.rindex("}\n</script>");open(tmp,"w",encoding="utf8").write(src[:k]+";window.__t=x=>eval(x)\n"+src[k:])
bad=[]
def check(n,c):
    print("ok " if c else "BAD",n)
    if not c:bad.append(n)
SET={"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False,"glasses":8,"guests":False}
ms=lambda d,h:int(datetime.datetime.fromisoformat(f"{d}T{h:02}:00:00+07:00").timestamp()*1000)
def saved(**s):
    o={"meta/set":{**SET,**s}}
    for i,k in enumerate(["mai","su","lang","phuong","quat","lai","gio",""]):
        d=f"2026-12-{10+i}";o["days/"+d]={"d":d,"i":{f"pom{ms(d,9)+j}":{"t":"Focus","p":1,"g":"","e":10,"a":10,"at":ms(d,9)+j,**({"s":k} if k else {})} for j in range(12)}}
    return o
async def main(name,TMP):
  ok=lambda n,c:check(f"{name}: {n}",c)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(seed):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.set_default_timeout(15000);g.on("pageerror",lambda e:ok(f"page error {e}",False));await g.clock.install(time=datetime.datetime.fromisoformat("2027-01-07T10:00:00+07:00"))
      await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})));await g.add_init_script(NAT.replace("'may'","'front'"))
      await g.goto("file://"+TMP);await up(g);return g
    async def up(g):
      await g.wait_for_function("window.__t&&window.__t('ready')");await tk(g,1200)
    I=lambda g,x:g.evaluate("x=>window.__t(x)",x);tk=lambda g,n=300:g.clock.run_for(n)
    async def view(g,v): await g.evaluate(f"__go('{v}')");await tk(g)
    async def length(g,n): await g.fill("#pomF",str(n));await g.dispatch_event("#pomF","change");await tk(g)
    shown=lambda g:g.eval_on_selector_all("#sds [data-k]","l=>l.map(e=>e.dataset.k)")
    A,B,C=["lai","gio"],["mai","quat","su"],["phuong","lang"]
    g=await dev(saved(seed="su"));await view(g,"uom")
    ok("length comes before seeds",await I(g,"!!($('lenC').compareDocumentPosition($('sds'))&4)"))
    ok("an older choice is kept in its own group",await I(g,"seedNow()")=="su")
    for n,w in[(1,A),(15,A),(16,B),(44,B),(45,C),(180,C)]:
      await length(g,n);ok(f"{n} minutes",await shown(g)==w and await g.locator("#sds [aria-pressed=true]").count()==1)
    await length(g,60);ok("first long seed",await I(g,"seedNow()")=="phuong");await g.click("#sds [data-k=lang]")
    await g.click("#lenC [data-v='10']");await tk(g);ok("first short seed",await I(g,"seedNow()")=="lai");await g.click("#sds [data-k=gio]")
    await g.click("#lenC [data-v='45']");await tk(g);ok("long seed remembered",await I(g,"seedNow()")=="lang")
    await g.click("#lenC [data-v='15']");await tk(g);ok("short seed remembered",await I(g,"seedNow()")=="gio")
    kept=json.loads(await g.evaluate("JSON.parse(sessionStorage.s).store"));await g.context.close();g=await dev(kept);ok("and when opened again",await I(g,"[seedNow(10),seedNow(25),seedNow(60)]")==["gio","su","lang"])
    # a seedling at rest
    await view(g,"uom");await g.click("#pomGo");await tk(g,5000);await g.click("#pomGo");await tk(g);ok("rests",await I(g,"S.pom.r")=="gio")
    await length(g,10);ok("still rests at a length that suits it",await I(g,"S.pom.r")=="gio")
    await length(g,60);ok("another group, another seed",not await I(g,"S.pom.r"));await g.click("#pomGo");await tk(g,5000);ok("started as a long one",await I(g,"[S.pom.s,S.pom.f]")==["lang",60])
    await length(g,10);ok("a new length leaves this session alone",await I(g,"[S.pom.s,S.pom.f]")==["lang",60] and await shown(g)==A)
    await g.click("#pomGo");await tk(g);ok("stopped, with a short one next: no long seedling",not await I(g,"S.pom.r") and await I(g,"seedNow()")=="gio")
    # the widget
    async def widget(f,mins,r=None):
      if r:await I(g,f"setPom({{...lens(),at:0,r:'{r}'}})")
      n=await I(g,"HS.sess().length");await g.evaluate(f"(()=>{{__s.taken=JSON.stringify([{{k:'pom',f:{f},b:5,at:Date.now()-{mins}*6e4}}]);__resume()}})()");await tk(g,900);return await I(g,f"HS.sess().length-{n}"),await I(g,"HS.sess()[0].k")
    ok("widget, 25 minutes",await widget(25,31)==(1,"su"))
    await tk(g,36e5);ok("widget, 60 minutes, with a short seedling at rest",(await widget(60,66,"gio"))[1]=="lang")
    # the grove
    await view(g,"vuon");await g.click("#vwC [data-y='2026']");await tk(g)
    ok("old sessions stay on their trees",await I(g,"['mai','su','lang','phuong','quat','lai','gio','cu'].every(k=>HS.sess().filter(s=>s.y==2026&&s.k==k).length==12)"))
    d=await g.evaluate("Object.fromEntries([...document.querySelectorAll('#vw g[data-k]')].map(e=>{const r=e.getBoundingClientRect();return[e.dataset.k,r.width*r.height]}))")
    ok(f"long trees are the largest",len(d)==8 and min(d[k] for k in C)>max(v for k,v in d.items() if k not in C))
    w=await g.evaluate("[...document.querySelectorAll('#vw g[data-k]')].map(e=>{const r=e.getBoundingClientRect();let n=0;for(let i=1;i<20;i++)for(let j=1;j<20;j++)if(document.elementFromPoint(r.x+r.width*i/20,r.y+r.height*j/20)?.closest('g[data-k]')==e)n++;return[e.dataset.k,n]})")
    ok(f"each can be tapped {w}",all(n>60 for _,n in w))
    for k0,f0,f1 in[("phuong",10,45),("lang",60,60),("gio",25,10),("quat",60,25)]:
      await view(g,"uom");await length(g,f0);await view(g,"vuon");await g.click("#vwC [data-y='2026']");await tk(g)
      if await g.locator("#vwC [data-v=by][data-y=kind]").get_attribute("aria-pressed")!="true":await g.click("#vwC [data-v=by][data-y=kind]");await tk(g)
      await g.click(f"#vwL [data-v=k][data-y={k0}]");await tk(g);await g.click("#vwL [data-v=seed]");await tk(g);ok(f"{k0} again, from {f0} minutes",await I(g,"[seedNow(),lens().f]")==[k0,f1])
    g=await dev({"meta/set":SET});ok("nothing chosen yet: golden apricot at 25",await I(g,"[seedNow(),lens().f]")==["mai",25])
    await b.close()
async def both():
    jobs=[]
    for name,page in[("phone","page/index.html"),("website","index.html")]:
        tmp=f"/tmp/seeds-{name}.html";ready(os.path.join(HERE,"..",page),tmp);jobs.append(main(name,tmp))
    await asyncio.gather(*jobs)
asyncio.run(both());sys.exit(1 if bad else 0)
