# Going out: exact budgets, unknown prices, a full calendar, taste by context, favourites, and money counted once. Invented places only.
import os,shutil,asyncio,json,datetime,re,tempfile
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
def ok(n,c): print(("ok  " if c else "BAD ")+n)
def at(d,h=12): return int(datetime.datetime.fromisoformat(f"{d}T{h:02}:00:00+07:00").timestamp()*1000)
def place(i,n,p=None,**k): return ("out/"+i,{"n":n,"p":p,"k":k.pop("k","pl"),"w":"","a":"","at":at("2026-12-01"),**k})
def visit(i,pl,d,s=None,tags=(),**ref): return ("after/"+i,{"r":"out","d":d,"c":at(d),"n":"","s":s,"l":None,"again":None,"tags":list(tags),"note":"","ref":{"place":pl,**ref}})
BASE={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
NOW="2027-01-04T09:00:00"   # a Monday
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    I=lambda g,x:g.evaluate("x=>window.__t(x)",x)
    async def tick(g,ms=900): await g.clock.run_for(ms);await g.wait_for_timeout(50)
    async def dev(seed,open_=True):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(NOW+"+07:00"))
      await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT+";window.Native&&(Native.locate=()=>setTimeout(()=>window.__here(JSON.stringify({la:10.7755,ln:106.7044})),50))");await g.goto("file://"+PAGE);await tick(g,1200)
      # the app's own list would crowd the invented one out
      await I(g,"FINDS.length=0")
      for q in("#askNo","#cashNo"):
        await g.evaluate(f"document.querySelector('{q}')?.click()");await tick(g,300)
      await g.click("#n-shop");await g.click("#r-out");await tick(g);return g
    async def pick(g,a,skip=()): return await I(g,f"outWk=weekOf(key()),outPick({json.dumps(a)},{json.dumps(list(skip))}).map(o=>({{n:o.id?venue(o.id).n:o.t,w:o.w,d:o.d}}))")
    async def rank(g,a): return await I(g,f"(()=>{{const r=ranked({json.dumps(a)},weekOf(key()));return{{l:r.l.map(o=>o.x.n),out:Object.fromEntries(r.dropped.map(o=>[o.x.n,o.out]))}}}})()")
    A=lambda **k:{"q":"",**{key:{"v":v} for key,v in k.items()}}

    # exact budgets and unknown prices
    g=await dev({**BASE,**dict([place("x1","Exactly Fifty",50),place("x2","One Over",51),place("x3","Free Garden",0),place("x4","No Price Named"),place("x5","Hundred",100)])})
    r=await rank(g,A(pay=1));ok("a price equal to the budget is in",{"Exactly Fifty","Free Garden"}<=set(r["l"]));ok("one over is out",r["out"].get("One Over")=="budget" and r["out"].get("Hundred")=="budget")
    ok("an unknown price stays, below the known ones",r["l"][-1]=="No Price Named");w=[x for x in await pick(g,A(pay=1,mix="mix")) if x["n"]=="No Price Named"];ok("and says it isn't known",bool(w) and "Price not known" in w[0]["w"])
    r=await rank(g,A(pay=0));ok("nothing: only free and unknown",r["l"]==["Free Garden","No Price Named"])
    ok("a total is shared out",await I(g,"outBudget({who:{v:2},n:{v:4},pay:{x:'400k in total'}})")==100 and await I(g,"outBudget({pay:{x:'120.000'}})")==120)
    ok("each and in all",(await I(g,"outSpendSay([{p:50},{p:0},{p:null}],{who:{v:1}})")).startswith("Planned: 50.000 ₫ each, 100.000 ₫ for 2. 1 without a price"))

    # hours, dates, the calendar
    g=await dev({**BASE,**dict([place("x1","Shuts At Five",30,h="8:00–17:00"),place("x2","Open Late",30,h="9:00–22:00"),place("x3","Saturday Show",30,f="2027-01-09",t="2027-01-09"),place("x4","Hours Unknown",30)])})
    r=await rank(g,A(when=[2]));ok("closed in the evening is out",r["out"].get("Shuts At Five")=="hours");ok("unknown hours aren't read as closed","Hours Unknown" in r["l"] and "Open Late" in r["l"])
    busy="rawE=[{id:'c',title:'x',all:false,d:'2027-01-09',d2:'2027-01-09',s:480,e:1320}],"
    ok("a full Saturday rules out a Saturday show",await I(g,busy+"outWk=weekOf(key()),ranked({q:'',when:{v:[0]}}).dropped.find(o=>o.x.n=='Saturday Show').out")=="calendar")
    ok("Sunday is still free",await I(g,busy+"ranked({q:'',when:{v:[0,1]}}).l.find(o=>o.x.n=='Open Late').days.join()")=="2027-01-10")
    ok("a short gap isn't enough",await I(g,"rawE=[{d:'2027-01-06',d2:'2027-01-06',s:1110,e:1290}],freeOn('2027-01-06',true)")==False)

    # taste depends on what it's for and who's coming
    seed={**BASE,**dict([place("q1","Quiet One",60,cat="cafe",ft={"quiet":1,"reading":1}),place("q2","Quiet Two",60,cat="cafe",ft={"quiet":1}),place("q3","Quiet Three",60,cat="cafe",ft={"quiet":1}),
      place("l1","Lively One",60,cat="cafe",ft={"lively":1}),place("l2","Lively Two",60,cat="cafe",ft={"lively":1}),place("l3","Lively Three",60,cat="cafe",ft={"lively":1}),
      visit("v1","q1","2026-10-01",5,["solo","reading"]),visit("v2","q2","2026-10-08",5,["solo","reading"]),visit("v3","l1","2026-10-15",1,["solo","reading"]),visit("v4","l1","2026-11-01",5,["group"]),visit("v5","l2","2026-11-08",5,["group"]),visit("v6","q2","2026-11-15",2,["group"])])}
    g=await dev(seed)
    solo=(await rank(g,A(who=0,**{"for":"read"},mix="new")))["l"];grp=(await rank(g,A(who=2,mix="new")))["l"]
    print("   alone to read:",solo[:3],"\n   with a group:",grp[:3])
    ok("alone and reading, the untried quiet place comes before the untried lively one",solo.index("Quiet Three")<solo.index("Lively Three"))
    ok("with a group, the other way round",grp.index("Lively Three")<grp.index("Quiet Three"))

    # going back to a favourite is not the same as finding something
    r=await pick(g,A(mix="fav"));ok("familiar leads with a favourite",any("Back to a favourite: you gave it" in x["w"] for x in r));
    r=await pick(g,A(mix="new"));ok("discovery brings in both untried places",{"Quiet Three","Lively Three"}<={x["n"] for x in r} and set((await rank(g,A(mix="new")))["l"][:2])=={"Quiet Three","Lively Three"})
    r=await pick(g,A(mix="mix"));w=" ".join(x["w"] for x in r);ok("a balance has both","New to you" in w and ("Back to a favourite" in w or "Been " in w))
    await I(g,"putO('q1',{...S.out.get('q1'),r:0})");ok("one she said no to stays out",(await rank(g,A(mix="fav")))["out"].get("Quiet One")=="rejected")
    await I(g,"outWk=weekOf(key()),planVenue(venue('q2'),'2027-01-09',{who:{v:0}})");ok("a planned one isn't offered again","Quiet Two" not in (await rank(g,A()))["l"])
    tid=await I(g,"S.out.get('q2').o");await I(g,f"log(uid(),{{t:'Go to Quiet Two',at:nw(),o:'{tid}'}},'2027-01-04'),1");ok("a favourite comes back once it's done","Quiet Two" in (await rank(g,A()))["l"])

    # unknown is not no; walking is measured in a straight line only
    g=await dev({**BASE,**dict([place("x1","Near",20,la=10.780,ln=106.700),place("x2","Across Town",20,la=10.850,ln=106.620),place("x3","Nowhere On Map",20),place("x4","No Parking",20,ft={"parking":0})])})
    await g.click("#dVen > summary");await g.fill("#vf-home","10.781, 106.701");await g.press("#vf-home","Enter");await tick(g)
    r=await rank(g,A(go="walk"));ok("too far to walk",r["out"].get("Across Town")=="walk");ok("an unplaced one isn't ruled out",{"Near","Nowhere On Map"}<=set(r["l"]))
    r=await rank(g,A(go="moto"));ok("only a known lack of parking counts",r["out"]=={"No Parking":"parking"})
    w=(await pick(g,A(go="walk")));ok("straight line, never minutes",any("in a straight line" in x["w"] for x in w) and not any(re.search(r"\bmin(ute)?s?\b",x["w"]) for x in w))
    await g.click("[data-v2=here]");await tick(g);ok("measuring from the phone, not saved",await I(g,"fromName()")=="where you are" and await I(g,"S.set.home.la")==10.781 and "10.7755" not in await g.evaluate("__s.store"))

    # her places
    await g.fill("#vnN","Corner Library");await g.press("#vnN","Enter");await tick(g);vid=await I(g,"[...S.out].find(([i,v])=>v.n=='Corner Library')[0]")
    await g.click(f"#vt-{vid} > summary");await tick(g);await g.click(f"#vt-wifi-{vid}");await tick(g);await g.click(f"#vt-wifi-{vid}");await tick(g);ok("the section stays open",await g.locator(f"#vt-{vid}").evaluate("e=>e.open"));ok("yes, then no",await I(g,f"S.out.get('{vid}').ft.wifi")==0)
    await g.click(f"#vt-wifi-{vid}");await tick(g);ok("then not known again",await I(g,f"'wifi' in S.out.get('{vid}').ft")==False)
    await g.click(f"#vr4-{vid}");await tick(g);await g.click(f"#ve-{vid} > summary");await tick(g);await g.fill(f"#vf-p-{vid}","35k");await g.press(f"#vf-p-{vid}","Enter");await tick(g);ok("rating and price kept",await I(g,f"S.out.get('{vid}').vr+'/'+S.out.get('{vid}').p")=="4/35")
    await I(g,"savePlaces([{n:'Corner Library',p:90,a:'Imported Street',g:'https://maps.app.goo.gl/abc'}])");ok("an import doesn't write over her price",await I(g,f"S.out.get('{vid}').p")==35 and await I(g,f"S.out.get('{vid}').a")=="Imported Street")

    # the conversation, on screen
    await g.fill("#outI","Somewhere to read");await g.click("#outF button");await tick(g)
    asked=[]
    for n in range(10):
      if not await g.locator("#outC .askc").count(): break
      h=await g.inner_text("#outC h2");asked.append(h.lower());btn=g.locator("#outC .ch button[data-v]").last
      await tick(g)
      if not await g.locator("#outC .ch button").count() and await g.locator("#oT").count(): await g.fill("#oT","Q3");await g.press("#oT","Enter");await tick(g);continue
      await btn.click();await tick(g)
      if await g.locator("#oN").count(): await g.click("#oN");await tick(g)
    ok("it asks how she'll get there",any("get there" in q for q in asked));ok("a plan comes out",await g.locator("#outC li[data-i]").count()>0)
    ok("no AI in the way",await g.locator("#outS #oH, #outS #outGo, #outS #dGem").count()==0)

    # money, once
    money={**BASE,**dict([place("x1","Tea Room",40),("spend/2027-01",{"i":{"m1":{"n":"Tea","p":45000,"c":"cafe","at":at("2027-01-03",15)}}}),visit("o_t1_2027-01-03","x1","2027-01-03",task="t1")])}
    g=await dev(money);spent=lambda: I(g,"[...S.spend.values()].flatMap(o=>Object.values(o)).filter(Boolean).length")
    await g.click("#aw-out [data-aw=open]");await tick(g);await g.click("#aw-out [data-link=m1]");await tick(g)
    ok("linked to what was already written",await I(g,"S.after.get('o_t1_2027-01-03').ref.spend")=="m1" and await spent()==1)
    await g.fill("#awPpl","2");await g.press("#awPpl","Tab");await tick(g);await g.fill("#awCost","90k");await g.press("#awCost","Tab");await tick(g)
    ok("a correction stays one expense",await spent()==1 and await I(g,"spFind('m1')[2].p")==90000)
    ok("per person from the record",await I(g,"visMemo=null,vPast(venue('x1')).each")==45000 and await I(g,"vPast(venue('x1')).n")==1)
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    await b.close()
asyncio.run(main())
