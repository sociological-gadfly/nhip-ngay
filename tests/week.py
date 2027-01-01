# The week's money, all the ideas, the terrace, the visitors and the seasons.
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
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200);return g
    T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s);SET={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    # money
    g=await dev("2026-12-30T08:50:00",{**SET,"shop/l1":{"n":"Desk lamp","p":450000,"at":1,"got":False},"shop/l2":{"n":"Olive oil","p":60000,"at":2,"got":False}})
    ok("Today asks nothing by itself",not await vis(g,"#ask") and not await vis(g,"#cash"));await g.evaluate("__go('tien')");ok("the week's money is asked in Money",await vis(g,"#cash"))
    await g.click("#c-cafe");await g.click("#c-home");await g.click("#c-food");await g.click("#c-o");await g.fill("#cashT","Vinyl records");await g.press("#cashT","Enter");ok("a category of her own",await I(g,"S.set.cats[0].n")=="Vinyl records" and await I(g,"S.plan.get(weekOf(key())).c.length")==4)
    await g.click("#cashNext");await g.click("#b-o");await g.fill("#cashT","lots");await g.press("#cashT","Enter");ok("a budget has to be a number: "+await T(g,"#tmsg"),await vis(g,"#cashT"));await g.fill("#cashT","1tr2");await g.press("#cashT","Enter")
    s=await I(g,"S.plan.get(weekOf(key())).s");print("  ",[(x["c"][:4],x["a"],x["t"]) for x in s]);tot=sum(x["a"] for x in s);ok(f"shares stay under the budget, some left free: {tot}",1.0e6<=tot<=1.12e6);ok("uses the shopping list",any("Olive oil, from your list"==x["t"] for x in s) and any("Desk lamp" in x["t"] for x in s))
    await g.click("#cashMore");await g.locator("#cash [data-n]").first.click()
    while await vis(g,"#cash"): await g.locator("#cash .y").first.click()
    ok("three kept, one left out",await I(g,"Object.keys(S.plan.get(weekOf(key())).p).length")==3);await g.evaluate("__go('shop')");await g.evaluate("__go('tien')");ok("not asked again",not await vis(g,"#cash"))
    for l in ["Cà phê với Lan 65k","Second-hand record 250k #vinyl","Pottery class 300k #pottery","just words"]: await g.fill("#spendBox",l);await g.press("#spendBox","Enter")
    ok("no price, no entry: "+await T(g,"#tmsg"),"Add the price" in await T(g,"#tmsg"));m=await I(g,"[...book().values()].flatMap(o=>Object.values(o)).map(x=>[x.n,x.p,catN(x.c)])");print("  ",m);ok("sorted, own category found, new one made",[x[2] for x in m]==["Cafés and friends","Vinyl records","Pottery"])
    await g.evaluate("__go('bep')");await g.locator("#shopL li:has-text('Olive') .ck").click();ok("a thing ticked off counts as spent",await I(g,"spent2(weekOf(key())).c.food")==60000);await g.locator("#shopDone li:has-text('Olive') .ck").click();ok("and not when unticked",await I(g,"spent2(weekOf(key())).c.food")==None)
    await g.evaluate("__go('tien')");await g.locator("#spendL select").first.select_option("~");await g.locator("#spendL form input").fill("Clay");await g.locator("#spendL form input").press("Enter");ok("moved to a new category",await I(g,"S.set.cats.map(c=>c.n).join()")=="Vinyl records,Pottery,Clay" and "Clay" in await T(g,"#moneyL"))
    await g.locator("#spendL [data-m=del]").last.click();ok("deleted",await I(g,"spent2(weekOf(key())).l.length")==2);await g.click("#undo");ok("undo",await I(g,"spent2(weekOf(key())).l.length")==3);print("  ",(await T(g,"#moneyBig")).strip(),"|",(await T(g,"#mBack")).replace("\n"," ")[:230])
    await g.locator("#moneyL .tt").first.click();await g.locator("#moneyL form input").fill("200k");await g.locator("#moneyL form input").press("Enter");ok("an amount can be changed",200000 in await I(g,"Object.values(S.plan.get(weekOf(key())).p).map(x=>x.a)"))
    n=await I(g,"(()=>{const a={'~m':{'spend/2026-12':1},'spend/2026-12':{d:'2026-12',i:{x:{n:'a',p:1}}}},b={'~m':{'spend/2026-12':2},'spend/2026-12':{d:'2026-12',i:{y:{n:'b',p:2},x:null}}};return JSON.stringify(merge2(a,b)['spend/2026-12'].i)})()");ok("two devices' spending is joined, deletions stay: "+n,json.loads(n)=={"x":None,"y":{"n":"b","p":2}})
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0)
    # a month later: the look back, and shares that follow the past
    st=json.loads(await g.evaluate("__s.store"));g=await dev("2027-01-26T09:00:00",st);await g.evaluate("__go('tien')");await g.click("#c-cafe");await g.click("#c-home");await g.click("#cashNext");ok("offers last week's budget only if there was one",not "like last week" in await T(g,"#cash"));await g.click("#cashNo");await g.evaluate("__go('shop')");await g.evaluate("__go('tien')");ok("December is there to look back on: "+(await T(g,"#mBack")).split("\n")[0],"DECEMBER" in (await T(g,"#mBack")).upper() and "you planned went where you meant" in await T(g,"#mBack"))
    # ideas
    g=await dev("2026-12-30T08:50:00",SET);await g.click("#planArea > summary");await g.click("#askNo");await g.click("#brwGo");t=await T(g,"#brw");ok("resistance exercises are there",t.count("Strength")>=5);await g.click("#br-4");await g.fill("#langs","French");await g.press("#langs","Tab");await g.clock.run_for(300);t=await T(g,"#brw");ok("and languages, by name",t.count("French")>=8 and "{" not in t)
    for i in range(9): await g.click(f"#br-{i}");n=await g.locator("#brw .btn").count();assert n>=8,(i,n)
    await g.locator("#brw .btn").first.click();ok("added from the list",await I(g,"todays().length")==1 and "on today" in await T(g,"#brw"));await g.click("#brwX")
    bad=await I(g,"LIB.flatMap((l,i)=>l.map(x=>[i,x[0],areaOf(fillL(x[0]),ATAG[i])])).filter(x=>x[0]!=x[2]).length");ok("every idea counts for its own side",bad==0)
    # visitors
    await g.evaluate("__go('front')");await g.clock.run_for(200);x=await I(g,"(()=>{const g=guest();return g&&{i:g.i,t:g.x.t}})()");ok(f"somebody is outside: {x}",x and await vis(g,"#gst"));await g.click("#scene [data-guest]",force=True);await g.click("#gY");ok("their invitation goes on the list",await I(g,"todays().length")==2 and "waiting while you do it" in await T(g,"#gst"))
    await g.evaluate("__go('may')");await g.clock.run_for(200);await g.locator(f"#today li:has-text('{x['t'][:18]}') .ck").click();await g.evaluate("__go('front')");await g.clock.run_for(200);ok("and they stay a while after","staying a little longer" in await T(g,"#gst"));await g.evaluate("__go('khac')");await g.click("#dGoals summary");ok("guest book","Visitors who came in" in await T(g,"#goalL") and x["t"] in await T(g,"#goalL"))
    await g.click("#dSet summary");await g.click("#setGuest");await g.evaluate("__go('may')");g2=await dev("2026-12-30T21:30:00",SET);ok("nobody calls late",not await vis(g2,"#gst"))
    # the terrace
    await g.evaluate("__go('front')");await g.clock.run_for(200);await g.click("#place");ok("the terrace starts empty","The terrace, with empty benches"==await g.get_attribute("#scene","aria-label"));n=await g.locator("#roof [data-r]").count();k=await g.locator("#roof [data-r]").first.get_attribute("data-r");await g.locator("#roof [data-r]").first.click();ok(f"three at a time, one taken up ({k})",n==3 and "On your list" in await T(g,"#roof"))
    q=await I(g,f"ROOF.find(x=>x[0]=='{k}')[2]");await g.evaluate("__go('may')");await g.clock.run_for(200);await g.locator("#today li",has_text=q).locator(".ck").click();await g.evaluate("__go('san')");await g.clock.run_for(200);ok("done, and it grows",await I(g,"roofNow().g.length")==1);await g.fill(f"#rn-{k}","A bold pigeon");await g.press(f"#rn-{k}","Enter");ok("keeps what was noticed","A bold pigeon" in await T(g,"#roof"))
    ok("out of season stays shut",await I(g,"(()=>{const o=[...ROOF].filter(x=>fitsNow(x[4])).map(x=>x[0]);return !o.includes('barrel')&&!o.includes('star')&&!o.includes('quat')&&o.includes('luffa')})()"))
    # seasons, on Vietnam's own calendar
    r=await I(g,"[[2026,11,30],[2027,1,1],[2027,1,6],[2027,3,10],[2027,5,20],[2027,8,14],[2030,1,2]].map(([y,m,d])=>{const s=sea(new Date(y,m,d,9));return [s.k,s.say,!!s.tet,!!s.moon]})");print("  ",r);ok("seasons",[x[0] for x in r]==["cool","hot","hot","hot","rain","rain","hot"] and r[2][1]=="Lunar New Year today" and r[6][1]=="Lunar New Year today" and r[1][2] and r[5][3])
    n=await I(g,"[...Array(31).keys()].filter(i=>sea(new Date(2027,6,i+1,15)).rain).length");ok(f"rain on {n} July afternoons, none in the morning or in March",10<=n<=26 and not await I(g,"sea(new Date(2027,6,3,9)).rain||sea(new Date(2027,2,3,15)).rain"))
    await b.close()
asyncio.run(main())
