# The things that turn up by themselves: when they come, how slowly, and that they stay. Spoilers.
import os,tempfile,shutil,asyncio,json,datetime,re,threading,functools,http.server
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},apps(){return JSON.stringify([{p:'v',n:'Video',on:true},{p:'m',n:'Mail',on:false}])},block(p,o){st.block=p+o;k()},gate(v){st.gate=v;k()},askUse(){st.use=true;k();__perm()},askOver(){st.over=true;k();__perm()},info(){},share(t){st.shared=t;k()},alive(){").replace("cal:st.cal}","cal:st.cal,use:!!st.use,over:!!st.over,gate:st.gate!==false}")
# a copy of the page that lets the test look inside
_s=open(PAGE,encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a): pass
KEY="AIzaStandInKeyStandInKeyStandIn123456"
async def main():
  I=lambda g,x:g.evaluate("x=>window.__t(x)",x);ok=lambda n,c:print("ok " if c else "BAD",n);T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s)
  srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=os.path.dirname(PAGE)));threading.Thread(target=srv.serve_forever,daemon=True).start()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])

    async def dev(when="2026-12-30T15:20:00",google=None,seed=None,w=412):
      c=await b.new_context(viewport={"width":w,"height":892},timezone_id="Asia/Ho_Chi_Minh",color_scheme="dark" if google else "light");g=await c.new_page();g.calls=[];g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if google:
        async def route(r):
          h={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"}
          if r.request.method=="OPTIONS": return await r.fulfill(status=204,headers=h)
          body=json.loads(r.request.post_data);t=body["contents"][0]["parts"][0]["text"];g.calls.append((r.request.url,r.request.headers.get("x-goog-api-key"),t,"tools" in body));s,x=google(t);await r.fulfill(status=s,body=json.dumps(x if s!=200 else {"candidates":[{"content":{"parts":[{"text":x if isinstance(x,str) else json.dumps(x)}]}}]}),headers={**h,"content-type":"application/json"})
        await c.route("https://generativelanguage.googleapis.com/**",route);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html",wait_until="domcontentloaded")
      else:
        if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
        await g.add_init_script(NAT);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html",wait_until="domcontentloaded")
      await g.clock.run_for(1200);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('front')");await g.clock.run_for(200);return g
    async def ask(g,q): await g.fill("#outI",q);await g.click("#outF button");await g.wait_for_timeout(300)
    async def shot(g,n): await g.clock.run_for(8000);await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    import datetime as D
    T0=D.date(2026,12,30);ms=lambda d,h=10:int(D.datetime(d.year,d.month,d.day,h,tzinfo=D.timezone(D.timedelta(hours=7))).timestamp()*1000)
    def past(n,glasses=8,pom=2,tasks=1,skip=()):
      s={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False,"glasses":8,"guests":False}}
      for i in range(1,n+1):
        if i in skip: continue
        d=T0-D.timedelta(days=i);k=d.isoformat()
        s["days/"+k]={"d":k,"i":{**{f"p{i}{j}":{"t":"Focus","p":1,"e":25,"a":25,"at":ms(d,min(23,9+j))} for j in range(pom)},**{f"t{i}{j}":{"t":"Read","e":30,"a":30,"at":ms(d,15)} for j in range(tasks)}}}
        s["water/"+k]={"d":k,"i":{f"w{i}{j}":ms(d,8) for j in range(glasses)}}
      return s
    F=lambda g:I(g,"[...S.found.keys()]")
    g=await dev();ok("a new house has nothing to say",await F(g)==[] and not await vis(g,"#luck") and not await vis(g,"#dLuck"))
    assert await I(g,"ideas(6,{low:1,room:15}).some(x=>x.t.startsWith('Sketch a moment') && x.kd=='hands' && x.e==15)")
    assert not await I(g,"ideas(6,{room:14}).some(x=>x.t.startsWith('Sketch a moment'))")
    print("ok intentional sketch fits a slow day with 15 minutes")
    for i in range(10): await I(g,"glass()")
    await I(g,"render()");ok("ten glasses in a day don't count as ten",await F(g)==[]);await g.close()
    g=await dev(seed=past(2));f=await F(g);ok(f"one turns up, not all at once: {f}",len(f)==1);ok("and the house only hints",await vis(g,"#luck") and "different" in await T(g,"#luck") and await I(g,"luckAt([...S.found.keys()][0])[3]") not in await g.inner_text("body"));await shot(g,"l1");await I(g,"render()");ok("still one",len(await F(g))==1)
    await g.click("#lkGo");ok("looked at",await g.locator("#luck svg [data-f]").count()>=1);await shot(g,"l2");await g.click("#lkOk");await I(g,"render()");ok("not a second on the same day",len(await F(g))==1 and not await vis(g,"#luck"));await g.evaluate("__go('khac')");ok("kept under More",await vis(g,"#dLuck"));await g.click("#dLuck summary");ok("with its story",len(await T(g,"#luckL"))>30);await g.evaluate("__go('front')")
    await I(g,"S.days.clear(),S.water.clear(),render()");ok("nothing leaves, whatever happens",len(await F(g))==1);await g.close()
    g=await dev(seed=past(2))
    await I(g,"S.days.set(key(),{a:{at:nw()},b:{at:nw()},c:{at:nw()}});render()")
    assert await g.locator("#gift button").count()==3
    await g.locator("#gift button").first.click(timeout=10000)
    assert await I(g,"S.home.size===S.h2.g+1 && S.found.size===1")
    print("ok choosing a piece keeps the discovery")
    await g.close()
    # totals
    g=await dev(seed=past(30,glasses=30,pom=24,skip=range(10,18)));s=await I(g,"luckSum()");ok(f"a day counts four hours and eight glasses at most: {s}",s["f"]==22*4 and s["w"]==22*8 and s["d"]==22 and s["b"]==22 and s["r"]==1);await g.close()
    g=await dev(seed=past(30));ok("no return without an absence",(await I(g,"luckSum()"))["r"]==0);await g.close()
    g=await dev(seed=past(8,tasks=0,pom=0));s=await I(g,"luckSum()");ok("water alone is enough for its own",s["w"]==64 and s["d"]==0 and (await F(g))==["frog"]);await g.close()
    # a year of ordinary days, one opening a day
    when=await b.new_page();await when.goto(f"http://127.0.0.1:{srv.server_port}/index.html",wait_until="domcontentloaded");await when.wait_for_timeout(500)
    y=await when.evaluate("""()=>window.__t(`(()=>{const L=[];let last=-9,have=new Set;for(let n=1;n<=400;n++){const s={f:n*50/60*.6,w:n*6,d:Math.floor(n*.7),b:Math.floor(n*.3),r:n>90?1:0};const x=LUCK.find(x=>!have.has(x[0])&&s[x[1]]>=x[2]);if(x){have.add(x[0]);L.push([n,x[0]])}}return L})()`)""");print("   day by day:",y);ok(f"all {len(y)} within a year or so, the first within days",len(y)==21 and y[0][0]<=3)
    # every one, near and far, by day and by night
    for w,hr,night in [("day",11,0),("dusk",17.5,.3),("night",21,1),("morning",7,0)]:
      await when.set_viewport_size({"width":900,"height":760});h=await when.evaluate("""([hr,n])=>{const e=window.__t(`(()=>{const have=new Set(ITEMS.map(x=>x[0])),grow={};for(const k of have)grow[k]=1;return scene({have:HAVE?have:new Set(["mat","lamp","jar"]),grow,night:${n},hr:${hr},found:LUCK.map(x=>x[0]),lvl:.6,sz:{L:sea().L},top:${n}?"#1c3a55":"#7cc4dd",low:${n}?"#3c5a68":"#e4f1ea"})})()`.replace("HAVE",String(hr!=7)));document.body.innerHTML='<svg viewBox="0 40 420 350" width="900" height="750">'+e+'</svg>';return e.includes("undefined")||e.includes("NaN")}""",[hr,night]);ok("drawn: "+w,not h);await when.screenshot(path=f"/tmp/L-{w}.png")
    await when.goto(f"http://127.0.0.1:{srv.server_port}/index.html",wait_until="domcontentloaded");await when.wait_for_timeout(500);await when.set_viewport_size({"width":1200,"height":1000});await when.evaluate("""()=>{window.__t('LUCK.forEach(x=>S.found.set(x[0],{at:1,seen:1}))');const l=window.__t('LUCK.map(x=>[x[3],luckView(x[0],{have:new Set(["mat","lamp","jar","pond"]),grow:{}})])');document.body.innerHTML='<div style="display:grid;grid-template-columns:repeat(6,1fr);gap:8px;padding:8px">'+l.map(([n,s],i)=>'<div style="font-size:12px">'+n+s.replace("<svg",'<svg width="185"').replace('id="hs"','id="hs'+i+'"').replaceAll("url(#hs)","url(#hs"+i+")")+'</div>').join("")+'</div>'}""");await when.screenshot(path="/tmp/L-near.png",full_page=True)
    await b.close()
asyncio.run(main())
