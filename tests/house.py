# Several useful things, one envelope: is the order explainable, are the limits kept, and is money counted once?
import os,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
from unfold import UNFOLD
def spends_(s):
    o={k:v for d in s if d.startswith("spend/") for k,v in s[d]["i"].items() if v}
    for d,v in s.items():
        if not d.startswith("tx/"): continue
        o.pop(d[3:],None)
        if not v.get("del") and v.get("k") in("out","save"): o[d[3:]]={**v,"p":v["a"]}
    return o
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
def ok(n,c): print(("ok  " if c else "BAD ")+n)
def at(d): return int(datetime.datetime.fromisoformat(d+"T12:00:00+07:00").timestamp()*1000)
SET={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
def sol(i,n,p,how="new",prob=None,**k): return ("sol/"+i,{"n":n,"p":p,"how":how,"prob":prob,"at":k.pop("at",at("2026-12-01")),**k})
def prob(i,n,**k): return ("prob/"+i,{"n":n,"tags":[],"place":"","urg":None,"fr":None,"safety":False,"st":"open","at":at("2026-12-01"),**k})
# invented household: six useful things that can't all be bought
HOME=dict([prob("light","The desk is too dark",fr=0,urg=0),prob("laundry","Laundry never dries",fr=1,urg=1),prob("wire","A socket sparks",safety=True,urg=0),prob("back","My back hurts at the desk",fr=0,urg=1),
 sol("lamp","Desk lamp",450000,prob="light",g={"use":0,"freq":0,"dur":0}),sol("bulb","Brighter bulb",90000,prob="light",g={"use":1,"freq":0,"dur":1}),sol("move","Move the desk to the window",None,"tidy",prob="light"),
 sol("rack","Drying rack",250000,prob="laundry",g={"use":0,"freq":1,"dur":1}),sol("socket","Socket repair",200000,"repair",prob="wire"),
 sol("chair","Office chair",1800000,"used",prob="back",g={"use":0,"freq":0,"dur":0},needs=["shelf"]),sol("shelf","Shelf to clear the corner",300000,g={"use":1,"freq":2}),
 sol("print","Framed print",350000,g={"use":2,"frus":2,"urg":2,"look":0}),sol("wardrobe","Wardrobe",900000,fit="no",g={"use":0,"freq":0})])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(seed,when="2026-12-31T09:00:00"):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200)
      await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('shop')");await g.evaluate("__go('sanh')");await tick(g);return g
    async def tick(g,ms=900): await g.clock.run_for(ms);await g.wait_for_timeout(60)
    async def store(g): return json.loads(await g.evaluate("__s.store"))
    spends=spends_
    names=lambda g:g.locator("#queueL li[style] > button b").all_inner_texts()
    async def open_(g,i,pre="q"):
      h=g.locator(f"#ho-{pre}-{i}")
      if await h.get_attribute("aria-expanded")!="true": await h.click();await tick(g)
    async def all_(g):
      x=g.locator("#queueL [data-h=all]")
      if await x.count() and "Show all" in await x.inner_text(): await x.click();await tick(g)
    async def fold(g,i):
      if not await g.locator(f"#{i}").evaluate("e=>e.open"): await g.click(f"#{i} > summary");await tick(g,300)

    g=await dev({**SET,**HOME});before=await store(g)
    ok("opening changes nothing",all(before[k]==v for k,v in HOME.items()) and not spends(before))
    ok("three shown, the rest folded",len(await names(g))==3);await all_(g);q=await names(g);print("   queue:",q)
    ok("safety first",q[0]=="Socket repair");ok("one place for each trouble",len([x for x in q if x in("Desk lamp","Brighter bulb")])==1)
    ok("the shelf rises above the chair that waits for it",q.index("Shelf to clear the corner")<q.index("Office chair") and "Office chair waits for it" in await g.inner_text("#queueL"))
    ok("looks count, but less than use",q.index("Framed print")>q.index("Drying rack"))
    ok("what can't go ahead is last",set(q[-2:])=={"Office chair","Wardrobe"} and "doesn't fit" in await g.inner_text("#queueL"))
    ok("together they cost more than the envelope","together" in await g.inner_text("#envBox"))

    # one envelope
    await fold(g,"dEnv");await g.fill("#hf-aside-free","400k");await g.press("#hf-aside-free","Enter");await tick(g);s=await store(g)
    ok("money put in isn't spending","400.000" in await g.inner_text("#envBox") and not spends(s) and len([k for k in s if k.startswith("env/")])==1)
    await all_(g);t=await g.inner_text("#queueL");ok("affordable ones say what they cost the top one",("Buying it now leaves Socket repair" in t or "doesn't delay Socket repair" in t))
    ok("no advice either way",not re.search(r"should|recommend|we suggest",t,re.I));ok("affording it doesn't move it up",await names(g)==q)
    await open_(g,"bulb") if await g.locator("#ho-q-bulb").count() else None
    top="lamp" if "Desk lamp" in q else "bulb"
    await open_(g,top);await fold(g,"hw-"+top);w=await g.inner_text(f"#hw-{top}");ok("the workings can be read",all(x in w for x in("Practical usefulness, 25%","Urgency, 20%","How it looks, 10%","from you said","from the trouble")))
    ok("cost per use",await g.locator("#queueL",has_text="a use, if used daily").count()==1)

    # earmarking: held for one thing, not for the others
    await open_(g,"rack");await fold(g,"hm-rack");await g.fill("#hf-aside-rack","250k");await g.press("#hf-aside-rack","Enter");await tick(g)
    ok("saved for one thing",'250.000 ₫ of it saved' in await g.inner_text("#envBox") and "650.000" in await g.inner_text("#envBox"))

    # bought: the price goes in through Afterwards, once
    await open_(g,"socket");await g.click("#queueL [data-h=got][data-id=socket]");await tick(g)
    ok("the Afterwards card opens",await g.is_visible("#aw-things #awCost"));ok("no price is made up",not spends(await store(g)))
    await g.fill("#awCost","220k");await g.press("#awCost","Tab");await tick(g);s=await store(g)
    ok("one expense, for the home",list(spends(s))==["h_socket"] and spends(s)["h_socket"]["p"]==220000 and spends(s)["h_socket"]["c"]=="home")
    ok("one record",[k for k in s if k.startswith("after/")]==["after/t_h_socket"])
    ok("the envelope paid",'430.000' in await g.inner_text("#envBox"));await all_(g);ok("and it leaves the queue","Socket repair" not in await names(g))
    await g.fill("#awCost","200k");await g.press("#awCost","Tab");await tick(g);ok("a corrected price is still one expense",list(spends(await store(g)))==["h_socket"] and "450.000" in await g.inner_text("#envBox"))

    # prerequisites can't go round in a circle
    await all_(g);await open_(g,"shelf");await fold(g,"he-shelf");opts=await g.locator("#hdp-shelf option").all_inner_texts();ok("nothing can wait for itself in a circle","Office chair" not in opts)
    # weights are hers
    await fold(g,"dWeigh");await g.fill("#hwt-look","90");await g.press("#hwt-look","Tab");await tick(g);ok("looks stay below use",await g.input_value("#hwt-look")=="24")
    await g.click("#weighB [data-h=reset]");await tick(g)

    # her own trouble, several ways out
    await g.fill("#probN","Shoes pile up by the door");await g.press("#probN","Enter");await tick(g);pid=[k[5:] for k,v in (await store(g)).items() if k.startswith("prob/") and v["n"].startswith("Shoes")][0]
    for how,line in(("tidy","Keep two pairs out"),("used","Low rack 120k")):
      await g.click(f"#h-newhow-{how}-{pid}");await g.fill(f"#hf-way-{pid}",line);await g.press(f"#hf-way-{pid}","Enter");await tick(g)
    t=await g.inner_text("#probL");ok("both ways listed, the free one too","Keep two pairs out" in t and "Low rack" in t and "Costs nothing" in t)
    await fold(g,"dStart");await g.click("#tb-3");await tick(g);ok("a common trouble brings three ways",await g.locator("#probL li li").count()==3)

    # the six questions still work, and feed the queue without new numbers
    await g.fill("#wishN","Kettle 300k");await g.press("#wishN","Enter")
    for i,x in enumerate([0,0,0,0,0,0]): await g.click(f"#wq-{i}-{x}")
    await g.click("#wv-want");await tick(g);await all_(g);ok("a saved want joins the queue","Kettle" in await names(g))
    await g.fill("#wishN","Rug 900k");await g.press("#wishN","Enter")
    for i in range(6): await g.click(f"#wq-{i}-2")
    await g.click("#wv-wait");await tick(g);ok("a deferred one stays out of it","Rug" in await g.inner_text("#wishL") and "Rug" not in await names(g))
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    await g.screenshot(path="/tmp/house.png")
    st=await store(g)

    # a month later
    h=await dev(st,"2027-02-02T09:00:00");ok("one quiet line","Socket repair, bought a month ago" in await h.inner_text("#revBox"))
    await h.click("#revBox [data-h=revo]");await tick(h)
    for k,v in(("useful",1),("happy",1),("holds",-1),("worth",0)): await h.click(f"#h-rv-{k}-{v}-socket");await tick(h,300)
    await h.click("#revBox button.btn");await tick(h);s=await store(h);ok("answers kept",s["sol/socket"]["rev"]=={"useful":1,"happy":1,"holds":-1,"worth":0,"end":1});ok("asked once",(await h.inner_text("#revBox")).strip()=="")

    # reviews move the same kind a little, and rule nothing out
    seed={**SET,**dict([sol("a","Fan one",300000,cat="Fan",rev={"useful":-1,"holds":-1,"end":1},st="bought"),sol("b","Fan two",300000,cat="Fan",rev={"useful":-1,"holds":-1,"end":1},st="bought"),sol("c","Fan three",300000,cat="Fan"),sol("d","Plain stool",300000,cat="Stool")])}
    r=await dev(seed);await open_(r,"c");await fold(r,"hw-c");a=int(re.search(r"(\d+) of 100",await r.inner_text("#hw-c")).group(1));await open_(r,"d");await fold(r,"hw-d");d=int(re.search(r"(\d+) of 100",await r.inner_text("#hw-d")).group(1))
    print("   after two poor fans:",a,"a stool:",d);ok("a little lower, still in the queue",0<d-a<=8 and "Fan three" in await names(r))
    await b.close()
asyncio.run(main())
