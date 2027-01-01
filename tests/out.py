# Going out as a conversation: the app's own questions, and an AI's (against a stand-in for Google).
import os,tempfile,shutil,asyncio,json,datetime,re,threading,functools,http.server
from playwright.async_api import async_playwright
from unfold import UNFOLD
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
        await c.route("https://generativelanguage.googleapis.com/**",route);await g.add_init_script(UNFOLD);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
      else:
        if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
        await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE)
      await g.clock.run_for(1200);await g.evaluate("""document.querySelector('#dExt').open=true;{const c=document.querySelector('[data-x=ext]');c.checked||c.click()}""");await g.clock.run_for(300);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('shop')");await g.evaluate("__go('tra')");return g
    async def ask(g,q): await g.fill("#outI",q);await g.click("#outF button");await g.wait_for_timeout(300)
    async def shot(g,n): await g.clock.run_for(8000);await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    # the app's own questions, on the phone
    g=await dev();ok("one question box, the rest folded away",await vis(g,"#outI") and not await vis(g,"#outL") and not await vis(g,"#mpP") and not await vis(g,"#dGem"));await shot(g,"o1")
    await ask(g,"Somewhere with a friend, not too dear");ok("doesn't ask who: "+await T(g,"#outC h2"),"in the mood for" in (await T(g,"#outC h2")).lower());await g.click("#outC [data-v=cafe]");await g.click("#outC [data-v=art]");await shot(g,"o2");await g.click("#oN");ok("then what it's for","FOR" in (await T(g,"#outC h2")).upper());await g.click("#outC [data-v=any]")
    ok("then when",'WHEN' in (await T(g,"#outC h2")).upper() and "Who" not in await T(g,"#outC"));await g.click("#outC [data-v='0']");await g.click("#outC [data-v='1']");await g.click("#oN");await g.click("#oO");await g.fill("#oT","about 60k");await g.click("#oF button");ok("then how she'll get there","GET THERE" in (await T(g,"#outC h2")).upper());await g.click("#outC [data-v=moto]");await g.click("#outC [data-v='0']");ok("asks where home is, once",await vis(g,"#oT") and not await vis(g,"#oO"));await g.fill("#oT","Quận 3");await g.press("#oT","Enter")
    s=await I(g,"ow().s");print("  ",[(x["id"] or x["t"],x["d"],x["w"]) for x in s]);ok("a plan of two or three",2<=len(s)<=3);ok("weekend days only",all(x["d"] in("2027-01-02","2027-01-03") for x in s));ok("within 60k, and art",all((x["p"] or 0)<=60 and "art" in x["g"] for x in await I(g,"ow().s.filter(x=>x.id).map(s=>{const x=outs().find(o=>o.id==s.id);return {p:x.p,g:tagsOf(x)}})")))
    ok("a café to look for, near home",any(not x["id"] and x["l"]=="quán cà phê Quận 3" for x in s));await shot(g,"o3")
    n=await g.locator("#outC [data-a=yes]").count();await g.locator("#outC [data-a=yes]").first.click();await g.locator("#outC [data-a=no]").first.click();q=await I(g,"[...S.tasks.values()].map(t=>[t.title,t.due])");ok(f"one added on its day: {q}",len(q)==1 and q[0][1] in("2027-01-02","2027-01-03") and "On your list" in await T(g,"#outC"))
    await g.click("#oM");s2=await I(g,"ow().s");ok("others are others, what was added stays",s2[0]["k"]==1 and not {x["id"] for x in s2 if x.get("k")!=1 and x["id"]}&{x["id"] for x in s if x["id"]})
    await g.click("#ow-N");ok("next week starts empty",await T(g,"#outC")=="" and await vis(g,"#oe-0"));await g.click("#oe-1");ok("‘free this weekend’ doesn't ask when or the cost","of 4" in await T(g,"#outC"));await g.click("#outC [data-v=any]");await g.click("#outC [data-v=any]");await g.click("#outC [data-v='2']");await g.click("#outC [data-v='3']");await g.click("#outC [data-v=flex]");s=await I(g,"ow().s.map(x=>[x.id,x.d,x.id&&outs().find(o=>o.id==x.id).p])");ok(f"free, next weekend: {s}",s and all(x[1] in("2027-01-09","2027-01-10") and not x[2] for x in s))
    await g.click("#ow-T");ok("this week is still there","On your list" in await T(g,"#outC"));await g.locator("#outC [data-web]").first.click();ok("a search can be sent on",(await g.evaluate("__s.shared")).startswith("https://www.google.com/maps/search/"));t0=await I(g,"S.tasks.size");await ask(g,"what should I cook");ok("cooking goes to Food: "+await T(g,"#tmsg"),"Food" in await T(g,"#tmsg") and await vis(g,"#mealGo"));await g.evaluate("__go('tra')")
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0)
    # every mix of answers gives a plan that keeps to them
    r=await I(g,"""(()=>{let bad=0,none=0,n=0;const K=OKIND.map(k=>[k[0]]).concat([["any"],["cafe","green"]]);for(const w of [weekOf(key()),wkAdd(weekOf(key()),1),wkAdd(weekOf(key()),4)]){outWk=w;for(const kind of K)for(const when of [[0],[1],[2],[3],[0,1]])for(const pay of [0,1,2,3]){n++;const s=outPick({kind:{v:kind},when:{v:when},pay:{v:pay},who:{v:0},far:{v:1}});if(!s.length)none++;if(s.length>3)bad++;for(const x of s){const d=dt(x.d).getDay();if(!winDays(w).includes(x.d)||!when.some(i=>i==0?d==6:i==1?d==0:d>0&&d<6))bad++;const o=x.id&&outs().find(y=>y.id==x.id);if(o&&((o.p||0)>[0,50,150,1e9][pay]||o.x?.includes(d)||o.t&&x.d>o.t||o.f&&x.d<o.f))bad++;if(pay==0&&!x.id&&/café/.test(x.t))bad++}}}outWk=weekOf(key());return [n,bad,none]})()""");ok(f"answers tried, broken, empty: {r}",r[1]==0)
    # places of her own
    await g.click("#dMap summary");await g.fill("#mpP","Café | Quán Lặng | 12 Hẻm Nhỏ, Quận 3 | any | 30k-50k | shade and few phones | https://example.com/a\nEvent | Long gone | X | 1/12-5/12 | free | over | https://example.com/c");await g.click("#mpGo");ok("a pasted café is taken",await I(g,"outs().some(x=>x.n=='Quán Lặng')") and not await I(g,"outs().some(x=>x.n=='Long gone')"));await g.click("#ow-N");await ask(g,"quiet café near home, alone, saturday, 50k");await g.click("#outC [data-v=any]");await g.click("#outC [data-v=flex]");s=await I(g,"ow().s");ok("and chosen, with nothing left to ask",await I(g,"ow().st")=="s" and any(x["id"] and x["id"].startswith("x") for x in s));await g.click("#dPlaces summary");ok("the whole list can be opened",await g.locator("#outL li").count()>=3)
    st=json.loads(await g.evaluate("__s.store"));h=await dev("2027-01-05T09:00:00",seed=st);ok("on Monday, next week has become this week","Quán Lặng" in await T(h,"#outC"))
    # an AI, only when asked for from More
    def good(t):
      if "Reply with the word" in t: return 200,"yes"
      ids=[x["id"] for x in json.loads(t[t.index("as JSON:")+8:t.index("Choose at most")])];return 200,{"picks":[{"id":ids[0],"day":"2027-01-02","why":"Slow, and indoors."},{"id":"b-invented","day":"2027-01-02","why":"x"},{"id":ids[1],"day":"2030-01-01","why":"y"}],"ideas":[{"title":"Look for a café with a garden","day":"2027-01-03","why":"z","search":"cà phê sân vườn Quận 3"}]}
    async def setup(f):
      g=await dev(google=f,w=1000);await g.evaluate("__go('khac')");await g.click("#dGem summary");await g.fill("#gemK",KEY);await g.click("#gemF button");await g.wait_for_timeout(400);return g
    async def plan(g,q):
      await g.evaluate("__go('shop')");await ask(g,q)
      for i in range(12):
        if await I(g,"ow().st")!="q": break
        await g.clock.run_for(300);await g.locator("#outC .ch button[data-v]").last.click()
        if await g.locator("#oN").count(): await g.click("#oN")
    async def choose(g):
      await g.evaluate("__go('khac')")
      if not await vis(g,"#gemGo"): await g.click("#dGem summary")
      await g.click("#gemGo");await g.wait_for_timeout(500);await g.evaluate("__go('shop')")
    g=await dev(google=good,w=1000);await g.evaluate("__go('khac')");await g.click("#dGem summary");await g.fill("#gemK","short");await g.click("#gemF button");ok("odd key stopped",not g.calls);await g.fill("#gemK",KEY);await g.click("#gemF button");await g.wait_for_timeout(400);ok("key kept after one plain request",len(g.calls)==1 and await I2(g,KEY))
    await plan(g,"something slow this week");ok("asking going out sends nothing to an AI",len(g.calls)==1)
    await choose(g);t=await T(g,"#outC");ok("only real places, on open days, and an idea named as one",await g.locator("#outC li").count()==3 and "b-invented" not in t and "an idea, not a checked place" in t and "2030" not in t);await shot(g,"o5")
    ok("no search tool, key in the header only",not any(x[3] for x in g.calls) and all(x[1]==KEY and KEY not in x[0]+x[2] for x in g.calls));ok("links open Google Maps, and no social media",await g.locator("#outC a[href^='https://www.google.com/maps/']").count()>=1 and await g.locator("#outC a[href*=tiktok],#outC a[href*=threads]").count()==0)
    s=await g.evaluate("localStorage.getItem('nhip')");ok("the key isn't in the lists",KEY not in s and KEY not in await g.content());await g.evaluate("__go('khac')")
    if not await vis(g,"#gemX"): await g.click("#dGem summary")
    await g.click("#gemX");ok("and can be forgotten",await g.evaluate("localStorage.getItem('nhip-gem')")==None)
    # when the AI fails, the plan stays as it was
    for name,f in [("over its limit",lambda t:(200,"yes") if "Reply with" in t else (429,{"error":{"message":f"Quota for {KEY}"}})),("nonsense",lambda t:(200,"yes") if "Reply with" in t else (200,"not json at all"))]:
      g=await setup(f);await plan(g,"a museum on saturday");before=await I(g,"JSON.stringify(ow().s)");await choose(g);ok(f"AI {name}: plan unchanged, key not shown",await I(g,"JSON.stringify(ow().s)")==before and KEY not in await g.inner_text("body"))
    g=await setup(lambda t:(400,{"error":{"message":"API key not valid"}}));ok("a wrong key isn't kept",await g.evaluate("localStorage.getItem('nhip-gem')")==None and "doesn't accept" in await T(g,"#tmsg"))
    await b.close()
async def I2(g,k): return k in (await g.evaluate("localStorage.getItem('nhip-gem')") or "")
asyncio.run(main())
