# Afterwards: one tap still completes, one record for each activity, money counted once, old data untouched
import os,shutil,asyncio,json,datetime,re,base64,hashlib,threading,http.server
from playwright.async_api import async_playwright
from unfold import UNFOLD
def spends_(s):
    o={k:v for d in s if d.startswith("spend/") for k,v in s[d]["i"].items() if v}
    for d,v in s.items():
        if not d.startswith("tx/"): continue
        o.pop(d[3:],None)
        if not v.get("del") and v.get("k") in("out","save"): o[d[3:]]={**v,"p":v["a"]}
    return o
HERE=os.path.dirname(os.path.abspath(__file__));TOP=os.path.join(HERE,"..");PAGE=os.path.join(TOP,"page","index.html")
src=open(os.path.join(HERE,"sync.py")).read()
CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
NAT=NAT.replace("alive(){","hasKey:()=>!!st.key,setKey(r,k2){st.key=k2?{repo:r,key:k2}:null;k()},http(id,path,body){pyhttp(st.key?st.key.key:'',path,body).then(r=>__http(id,r[0],r[1]))},alive(){")
exec(src[src.index("class Hub:"):src.index("async def main")])
def ok(n,c): print(("ok  " if c else "BAD ")+n)
T=datetime.datetime.fromisoformat("2026-12-31T19:00:00+07:00");at=lambda d:int(datetime.datetime.fromisoformat(d+"T12:00:00+07:00").timestamp()*1000)
OLD={"meta/pantry":{"l":[{"id":"p1","n":"eggs","q":"10","u":"","x":""}]},
 "meta/cook":{"r":{"thitkho":2},"h":[["2026-12-20","thitkho"]]},
 "spend/2026-12":{"d":"2026-12","i":{"sabc":{"n":"Desk lamp","p":450000,"c":"home","at":at("2026-12-29")}}},
 "days/2026-12-30":{"d":"2026-12-30","i":{"l1":{"t":"Walk","o":"w1","g":"","e":20,"a":0,"at":at("2026-12-30")}}},
 "tasks/c1":{"id":"c1","title":"Cook Trứng sốt cà chua","tag":"home","mins":20,"due":"2026-12-31","time":None,"rep":None,"big":False,"meal":1,"at":1,"spent":0}}
async def main():
  hub=Hub();asked=[]
  class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=TOP,**k)
    def log_message(s,*a): pass
  srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    css="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}"
    async def dev(phone,seed=None):
      c=await b.new_context(viewport={"width":412 if phone else 1200,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=T)
      c.on("request",lambda r:asked.append(r.url) if "googleapis" in r.url else None)
      if phone:
        await g.expose_function("pyhttp",lambda k,path,body:hub.call(k,path,body,"phone"))
        if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
        await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE)
      else:
        async def route(r):
          if r.request.method=="OPTIONS": return await r.fulfill(status=204,headers={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"})
          s,x=hub.call(r.request.headers.get("authorization","")[7:],r.request.url.split("/repos/me/box")[1],r.request.post_data or "","pc")
          await (r.abort() if s==0 else r.fulfill(status=s,body=x,headers={"access-control-allow-origin":"*","content-type":"application/json"}))
        await c.route("https://api.github.com/**",route);await g.add_init_script("localStorage.getItem('nhip-gem')||localStorage.setItem('nhip-gem',JSON.stringify({k:'AIzaTESTTESTTESTTESTTEST',m:'x'}))");await g.add_init_script(UNFOLD);await g.goto(f"http://127.0.0.1:{srv.server_port}/page/index.html")
      await g.add_style_tag(content=css);await g.clock.run_for(1200);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);return g
    async def tick(g,ms=1200): await g.clock.run_for(ms);await g.wait_for_timeout(80)
    async def store(g): return json.loads(await g.evaluate("window.Native?Native.load():localStorage.getItem('nhip')") or "{}")
    keys=lambda s,p:sorted(k for k in s if k.startswith(p))
    spends=spends_
    async def room(g,r): await g.evaluate("__go('shop')");await g.evaluate("__go('"+{"food":"bep","things":"sanh","out":"tra","money":"tien"}[r]+"')");await tick(g,300)
    async def openA(g,r,name):
      await room(g,r);h=g.locator(f"#aw-{r} li",has_text=name).first.locator("[data-aw=open]")
      if await h.get_attribute("aria-expanded")!="true": await h.click();await tick(g,300)
    async def tap(g,sel): await g.locator(sel).first.click();await tick(g)

    # old data, then one tap
    g=await dev(True,OLD);s=await store(g)
    ok("old records unchanged",all(s.get(k)==v for k,v in OLD.items()));ok("nothing made up",not keys(s,"after/") and not keys(s,"tags/"))
    await room(g,"food");ok("an old rating shows",await g.locator("#aw-food li",has_text="Caramel pork and eggs").count()==1)
    await g.evaluate("__go('may')");await g.locator("#today li",has_text="Cook").locator(".ck").click();await tick(g);s=await store(g)
    ok("one tap completes, no record",not keys(s,"after/") and "tasks/c1" not in s);ok("cooking adds no expense",list(spends(s))==["sabc"])
    await room(g,"food");ok("eggs worked out from the recipe","About 6 left" in await g.inner_text("#panL"))

    # filling it in, then changing it a week later
    n="Eggs in tomato sauce";await openA(g,"food",n)
    await tap(g,"#aw-food [data-aw=l][data-v='2']");await tap(g,"#aw-food [data-aw=tag][data-v=tasty]")
    await g.fill("#awFind","Cay xè");await g.press("#awFind","Enter");await tick(g)
    await g.fill("#awNote","less salt");await tick(g,2000)
    await g.click("#aw-food details summary:has-text('What it used')");await g.fill("#awu-trung","2");await g.press("#awu-trung","Tab");await tick(g)
    await g.clock.set_system_time(T+datetime.timedelta(days=8));await tick(g,6000)
    await openA(g,"food",n);await tap(g,"#aw-food [data-aw=l][data-v='1']");s=await store(g);rec=s.get(keys(s,"after/")[0])
    ok("one record after editing",keys(s,"after/")==["after/f_shak_2026-12-31"])
    ok("keeps tags, note and amounts",len(rec["tags"])==2 and rec["note"]=="less salt" and rec["use"]["trung"]==2 and rec["l"]==1)
    ok("corrected amount reaches the pantry","About 8 left" in await g.inner_text("#panL"));ok("still no expense",list(spends(s))==["sabc"])
    await g.click("#undo");await tick(g);ok("undo restores",(await store(g))["after/f_shak_2026-12-31"]["l"]==2)

    # a purchase and an outing: money lives once
    await openA(g,"things","Desk lamp");await tap(g,"#aw-things [data-aw=s][data-v='4']");await tap(g,"#aw-things [data-aw=again][data-v='0']")
    await g.fill("#awCost","400k");await g.press("#awCost","Tab");await tick(g);s=await store(g)
    ok("price corrected in place",list(spends(s))==["sabc"] and spends(s)["sabc"]["p"]==400000 and "p" not in s["after/t_sabc"])
    await g.evaluate("__go('may')");await g.fill("#box","Go to Tao Đàn Park today");await g.press("#box","Enter");await tick(g);await g.locator("#today li",has_text="Tao Đàn").locator(".ck").click();await tick(g)
    await openA(g,"out","Tao Đàn")
    for v in("50k","60k"): await g.fill("#awCost",v);await g.press("#awCost","Tab");await tick(g)
    s=await store(g);m=[k for k in spends(s) if k.startswith("a_")]
    ok("one money entry for an outing",len(m)==1 and spends(s)[m[0]]["p"]==60000)
    await tap(g,"#aw-out [data-aw=drop]");ok("removing details leaves the money",m[0] in spends(await store(g)))
    await g.fill("#shopBox","desk lamp 500k") if await g.is_visible("#shopBox") else None
    if await g.is_visible("#shopBox"): await g.click("#shopAdd button");await tick(g,300);await room(g,"things");await g.fill("#wishN","desk lamp");await g.press("#wishN","Enter");await tick(g,300);[await g.click(f"#wq-{i}-2") for i in range(6)];ok("says what she said last time, where a purchase is weighed","wouldn't buy it again" in await g.inner_text("#wishQ"))

    # untick, tick again, with sync
    ph=await dev(True);pc=await dev(False)
    async def wait():
      for _ in range(3):
        for x in(ph,pc): await x.clock.run_for(32000);await x.wait_for_timeout(150)
    async def connect(x):
      await x.click("#dSync > summary");await x.click("#syncSet summary");await x.fill("#ghRepo","https://github.com/me/box");await x.fill("#ghKey","github_pat_right_right_right");await x.click("#syncOn");await x.wait_for_timeout(300);await x.clock.run_for(500)
    await room(ph,"money");await ph.fill("#shopBox","Lamp 180k");await ph.click("#shopAdd button");await tick(ph);await connect(ph);await connect(pc);await wait()
    got=ph.locator("#shopS li",has_text="Lamp").locator("[data-s=got]")
    await got.click();await wait();await got.click();await wait();await got.click();await wait();await wait()
    for x,who in((ph,"phone"),(pc,"pc")): v=spends(await store(x));ok(f"ticked again, still counted once ({who})",len(v)==1 and list(v.values())[0]["p"]==180000)

    # two devices offline
    await ph.evaluate("__go('may')");await ph.fill("#box","Go to Gia Định Park today");await ph.press("#box","Enter");await ph.fill("#box","Go to Tao Đàn Park today");await ph.press("#box","Enter");await tick(ph)
    for n in("Gia Định","Tao Đàn"): await ph.locator("#today li",has_text=n).locator(".ck").click();await tick(ph)
    await wait();hub.down={"phone","pc"}
    await openA(ph,"out","Gia Định");await tap(ph,"#aw-out [data-aw=s][data-v='5']");await ph.fill("#awFind","shady");await ph.press("#awFind","Enter");await tick(ph)
    await openA(pc,"out","Tao Đàn");await tap(pc,"#aw-out [data-aw=s][data-v='2']");await pc.fill("#awFind","Shady");await pc.press("#awFind","Enter");await tick(pc)
    await openA(pc,"out","Gia Định");await tap(pc,"#aw-out [data-aw=again][data-v='1']")
    hub.down=set();await wait();await wait()
    a,c=await store(ph),await store(pc)
    ok("both devices agree",keys(a,"after/")==keys(c,"after/") and all(a[k]==c[k] for k in keys(a,"after/")+keys(a,"tags/")))
    ok("one record for each outing",len(keys(a,"after/"))==2);ok("the same new tag is one tag",len(keys(a,"tags/"))==1)

    # tags: rename, merge
    await ph.evaluate("__go('khac')");await ph.click("#dTags summary");tid=keys(await store(ph),"tags/")[0][5:]
    await ph.click(f"#tg-{tid}");await ph.fill("#tgN","Dappled");await ph.press("#tgN","Enter");await tick(ph)
    ok("renamed, old name kept as an alias",(await store(ph))["tags/"+tid]["al"]==["shady"])
    await ph.fill("#tagQ","shady");await tick(ph,300);ok("search finds the alias",await ph.locator("#tagL li",has_text="Dappled").count()==1);await ph.fill("#tagQ","")
    if await ph.locator("#tgM").count()==0: await ph.click(f"#tg-{tid}")
    await ph.select_option("#tgM","quiet");await tick(ph);await wait();s=await store(pc)
    ok("merge reaches the other device",s["tags/"+tid]["to"]=="quiet" and "Dappled" in s["tags/quiet"]["al"])

    # external tools are off until she says so
    n0=len(asked);await room(pc,"out");await pc.fill("#outI","a quiet place this weekend");await pc.click("#outF button");await tick(pc,2000)
    ok("AI parts hidden",not await pc.is_visible("#goals") and not await pc.is_visible("#dGem") and not await pc.is_visible("#oH"))
    ok("no request to an AI, even with a saved key",len(asked)==n0==0)
    await pc.evaluate("__go('khac')");await pc.click("#dExt summary");await pc.click("[data-x=ext]");await tick(pc);ok("and on when she wants them",await pc.is_visible("#dAI summary") and await pc.is_visible("#dGem summary"))
    ok("no sideways scroll",await ph.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    await openA(g,"food","Eggs in tomato sauce");await g.locator("#aw-food").screenshot(path="/tmp/after.png")
    await b.close()
asyncio.run(main())
