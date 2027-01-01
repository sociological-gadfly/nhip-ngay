# The day's three questions: do they stay out of the way, suggest what fits, and remember what became of it?
import os,tempfile,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},apps(){return JSON.stringify([{p:'v',n:'Video',on:true},{p:'m',n:'Mail',on:false}])},block(p,o){st.block=p+o;k()},gate(v){st.gate=v;k()},askUse(){st.use=true;k();__perm()},askOver(){st.over=true;k();__perm()},info(){},share(t){st.shared=t;k()},alive(){").replace("cal:st.cal}","cal:st.cal,use:!!st.use,over:!!st.over,gate:st.gate!==false}")
# a copy of the page that lets the test look inside
_s=open(PAGE,encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
async def main():
  I=lambda g,x:g.evaluate("x=>window.__t(x)",x);ok=lambda n,c:print("ok " if c else "BAD",n);D=lambda s,h=9:int(datetime.datetime.fromisoformat(f"{s}T{h:02}:00:00+07:00").timestamp()*1000)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(when,seed=None):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200);await g.evaluate("""document.querySelector('#dExt').open=true;{const c=document.querySelector('[data-x=ext]');c.checked||c.click()}""");await g.clock.run_for(300);return g
    vis=lambda g,s:g.is_visible(s);titles=lambda g:I(g,"S.ask.s.filter(x=>!x.k).map(x=>x.t)")
    async def plan(g): await g.click("#planArea > summary");await g.wait_for_selector("#ask,#askGo",state="visible");await g.wait_for_timeout(200);await g.clock.run_for(300)
    # first day, nothing known
    g=await dev("2026-12-30T08:50:00");ok("waits to be asked",not await vis(g,"#ask") and not await vis(g,"#cash"));await plan(g);ok("and then asks",await vis(g,"#ask"));await g.click("#q0-0");await g.click("#q1-2");await g.click("#q1-3");await g.click("#q1-3");ok("Next can be read",await g.evaluate("(()=>{const s=getComputedStyle(document.querySelector('#askNext'));return s.color!=s.backgroundColor})()"));await g.click("#q2-0");await g.click("#askNext")
    s=await I(g,"S.ask.s");ok(f"tired, an hour, body: {[(x['t'],x['e']) for x in s]}",len(s)==3 and all(x["a"]==2 and x["e"]<=60 and x["low"] for x in s) and len({x["kd"] for x in s})==3);a=await titles(g)
    await g.click("#askMore");c=await titles(g);ok("others are others",c and not set(a)&set(c))
    await g.locator("#ask .y").first.click();ok("added for today",await I(g,"todays().length")==1);await g.click("#undo");ok("undo",await I(g,"todays().length")==0 and await I(g,"Object.values(S.goals.get(key())).filter(Boolean).length")==0)
    await g.locator("#ask [data-n]").first.click();
    while await vis(g,"#ask"): await g.locator("#ask .y").first.click()
    ok("closes when all are answered, and can be asked again",await vis(g,"#askGo") and await vis(g,"#now"))
    g=await dev("2026-12-30T09:10:00",json.loads(json.loads(await g.evaluate("sessionStorage.s"))["store"]));await plan(g);ok("asks once a day",not await vis(g,"#ask"))
    await g.click("#askGo");await g.click("#q0-o");await g.fill("#askT","mệt");await g.click("#askF button");await g.click("#q1-o");await g.fill("#askT","Call the landlord 10m #home");await g.press("#askT","Enter");await g.click("#q2-o");await g.fill("#askT","2h");await g.click("#askF button");await g.click("#askNext")
    s=await I(g,"S.ask.s");ok(f"own words lead: {[(x['t'],x['e'],x.get('tag')) for x in s]}",s[0]["t"]=="Call the landlord" and s[0]["e"]==10)
    await g.click("#askAI");t=await g.evaluate("__s.shared");ok("prompt carries the answers","mệt" in t and "Call the landlord" in t and "{" not in t);await g.screenshot(path="/tmp/h1.png",full_page=True);await g.fill("#ansA","nothing useful");await g.click("#ansB");ok("odd reply stopped, box stays",await vis(g,"#ansA"));n=await I(g,"S.tasks.size");await g.fill("#ansA","Sure!\nRead one paper 30m today #research\nStretch 10m today #health");await g.click("#ansB");ok("two tasks back, card closed",await I(g,"S.tasks.size")==n+2 and not await vis(g,"#ask"))
    # evening, or work in hand: no questions
    g=await dev("2026-12-30T21:00:00");await g.evaluate("0");ok("quiet in the evening",not await vis(g,"#ask") and not await vis(g,"#askL"))
    # a week behind her
    sd={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False},"meta/ask":{"d":"2026-12-26","st":"done"},"tasks/n1":{"title":"Draft the abstract","mins":60,"due":"2027-01-01","at":1},"tasks/n3":{"title":"Buy a lamp","mins":30,"at":2}}
    for d in ["2026-12-28","2026-12-29","2026-12-31"]: sd["days/"+d]={"d":d,"i":{"b"+d[-2:]:{"t":"Read the archive","g":"research","e":30,"a":25,"o":"z"+d[-2:],"at":D(d,10)}}}
    sd["goals/2026-12-29"]={"d":"2026-12-29","i":{"g1":{"t":"Read the archive","a":0,"e":30,"o":"z29","at":1},"g2":{"t":"Draft the abstract","a":0,"e":60,"o":"n1","at":1},"g5":{"t":"Tidy one surface","a":3,"x":1,"at":1}}}
    sd["goals/2026-12-31"]={"d":"2026-12-31","i":{"g3":{"t":"Draft the abstract","a":0,"e":60,"o":"n1","at":1}}}
    g=await dev("2027-01-04T08:00:00",sd);await plan(g);t=await g.inner_text("#ask");ok("Monday looks back: "+t.split("\n")[2],"finished 1" in t and "1 stayed open" in t and "Read the archive" in t)
    await g.click("#q0-2");await g.click("#q1-0");await g.click("#q1-3");await g.click("#q2-2");await g.click("#askNext");s=await I(g,"S.ask.s");print("  ",[(x["t"],x["e"],x["w"]) for x in s]);n=[x["t"] for x in s]
    ok("the twice-left one first, and smaller",n[0]=="Draft the abstract" and s[0]["e"]==30);ok("what keeps coming back, what waits, not what was refused","Read the archive" in n and "Buy a lamp" in n and "Tidy one surface" not in n)
    await g.locator("#ask [data-n]").first.click();ok("No to a leftover moves it to Later, not away",await I(g,"S.tasks.get('n1').due")==None and await I(g,"S.tasks.has('n1')"));await g.locator("#ask .y").first.click();x=await I(g,"todays()[0].title");await g.click("#askDone");await g.locator("#today .ck").first.click()
    await g.evaluate("__go('khac')");await g.click("#dGoals summary");t=await g.inner_text("#goalL");print("  ",t.replace("\n"," | ")[:420]);ok("notes finished, open, refused, repeated",x in t.split("Last week")[0] and "Still open: Draft the abstract" in t and "Said no to: Draft the abstract" in t and "Kept coming back: Read the archive" in t)
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0)
    # a running session reaches both widgets' data
    await g.evaluate("__go('uom')");await g.click("#pomGo");await g.clock.run_for(900);w=await g.evaluate("JSON.parse(__s.widget).slice(0,3).map(x=>x.k+' '+x.t)");ok(f"widgets are told: {w}",w[0].startswith("Focus Until") and w[1].startswith("Break") and await g.evaluate("JSON.parse(__s.pom).at>0"))
    await g.evaluate("__pause()");ok("and again on leaving",await g.evaluate("!!JSON.parse(__s.pom).seen"))
    await b.close()
asyncio.run(main())
