# The Shopping tab: meals for a budget, need or want, and going out.
import os,tempfile,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},apps(){return JSON.stringify([{p:'v',n:'Video',on:true},{p:'m',n:'Mail',on:false}])},block(p,o){st.block=p+o;k()},gate(v){st.gate=v;k()},askUse(){st.use=true;k();__perm()},askOver(){st.over=true;k();__perm()},info(){},share(t){st.shared=t;k()},alive(){").replace("cal:st.cal}","cal:st.cal,use:!!st.use,over:!!st.over,gate:st.gate!==false}")
# a copy of the page that lets the test look inside
_s=open(PAGE,encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
async def main():
  I=lambda g,x:g.evaluate("x=>window.__t(x)",x);ok=lambda n,c:print("ok " if c else "BAD",n)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(when,seed=None):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT);await g.goto("file://"+PAGE);await g.clock.run_for(1200)
      await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.click("#n-shop");return g
    T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s);SET={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    async def shot(g,n): await g.clock.run_for(8000);await g.evaluate("document.activeElement?.blur()");await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    g=await dev("2026-12-30T14:50:00",SET)
    # food
    ok("opens on food",await vis(g,"#mealGo") and not await vis(g,"#moneyS") and not await vis(g,"#outS"));ok("a million to begin with",await g.input_value("#mB")=="1tr");await g.click("#mealGo")
    m=await I(g,"[meal().d,basket(meal().d,meal()).n,meal().d.map(k=>dishOf(k)[4]),meal().d.map(k=>dishOf(k)[3])]");print("  ",m,"|",(await T(g,"#mealL .big2")));ok("five dishes for ten meals, under budget",len(m[0])==5 and m[1]<=1e6);ok("fish, a plant dish, both ways of cooking","fish" in m[2] and "plant" in m[2] and set(m[3])=={"pot","steam"})
    await g.locator("#mealL .tt").first.click();ok("steps open","keep" in (await T(g,"#mealL .how")).lower() or "half" in await T(g,"#mealL .how"));await shot(g,"g1");w=m[0][2];await g.click(f"#sw-{w}");n=await I(g,"meal().d");ok("swap changes one dish",len(n)==5 and w not in n and len(set(n)&set(m[0]))==4)
    await g.fill("#mO","seafood, pork");await g.press("#mO","Tab");await g.click("#mealGo");k=await I(g,"meal().d.map(k=>dishOf(k)[4])");ok(f"left out: {k}",k and not set(k)&{"fish","pork"})
    await g.fill("#mO","");await g.press("#mO","Tab");await g.fill("#mB","250k");await g.press("#mB","Tab");await g.click("#mealGo");n=await I(g,"[meal().d.length,basket(meal().d,meal()).n]");ok(f"a small budget gets fewer dishes, said plainly: {n}",0<n[0]<5 and n[1]<=250000 and "That's what fits" in await T(g,"#mealL"))
    await g.fill("#mB","1tr");await g.press("#mB","Tab");a=await I(g,"basket(['cahap','canhbi'],{...meal(),home:''}).n");c=await I(g,"basket(['cahap','canhbi'],{...meal(),home:'eggs, pumpkin'}).n");ok(f"what's at home isn't bought {a}>{c}",c<a)
    # every kind of week stays inside its budget, and every dish can come up
    r=await I(g,"(()=>{const seen=new Set;let bad=0;for(let s=0;s<120;s++)for(const n of [6,10,14]){const m={...meal(),b:1e6,n,salt:s,no:[],ppl:1+s%2},d=mealPlan(m);d.forEach(x=>seen.add(x));if(basket(d,m).n>1e6||new Set(d).size!=d.length)bad++}return [bad,seen.size,DISH.length,DISH.every(d=>Object.keys(d[6]).every(k=>ING[k])&&d[7].length==3)]})()");ok(f"360 weeks tried: {r}",r[0]==0 and r[1]==r[2] and r[3])
    await g.click("#mealGo");await g.click("#mealBuy");n=await I(g,"wants().length");t0=await I(g,"wants().reduce((a,i)=>a+i.p,0)==basket(meal().d,meal()).n");ok(f"{n} things on the list, prices match",n>6 and t0);await g.click("#mealBuy");ok("not twice",await I(g,"wants().length")==n);await g.click("#mealDays");await g.click("#mealDays");d=await I(g,"[...S.tasks.values()].filter(t=>t.meal).map(t=>[t.title,t.due])");print("  ",d);ok("cooking days within the week",len(d)==5 and d[0][1]=="2026-12-30" and d[-1][1]<"2027-01-06")
    await g.locator("#shopL .tt").first.click();ik=await I(g,"wants()[0].ik");await g.locator("#shopL form input").fill("Something 200k");await g.locator("#shopL form input").press("Enter");await g.locator("#shopL .ck").first.click();ok("remembers what it really cost",await I(g,f"(()=>{{const i=[...S.shop.values()].find(i=>i.ik=='{ik}'&&i.got);return Math.abs(priceOf('{ik}')-200000/i.q)<.01}})()"));ok("and counts it as food",await I(g,"spent2(weekOf(key())).c.food")==200000)
    # things
    await g.click("#r-things");v=await I(g,"[[0,0,0,0,0,0],[0,2,0,0,0,0],[2,0,0,1,0,0],[2,2,2,2,2,2],[1,1,1,0,1,0],[2,2,2,3,0,0],[1,0,2,0,0,2]].map(a=>weigh(a).v)");ok(f"verdicts {v}",v==["need","want","want","wait","need","wait","wait"])
    async def think(n,a):
      await g.fill("#wishN",n);await g.press("#wishN","Enter")
      for i,x in enumerate(a): await g.click(f"#wq-{i}-{x}")
    await think("Rug 900k",[2,2,2,2,2,2]);await shot(g,"g2");ok("the main button can be read",await g.evaluate("(()=>{const s=getComputedStyle(document.querySelector('#wishQ .go2'));return s.color!=s.backgroundColor})()"));ok("not yet: "+(await T(g,"#wishQ h2")),"NOT YET" in (await T(g,"#wishQ h2")).upper());await g.click("#wv-wait");ok("asks again in thirty days","29 January" in await T(g,"#wishL"))
    await think("Desk lamp 450k",[2,0,0,1,0,0]);await g.click("#wv-want");await g.locator("#wishL [data-m=aside]").click();ok("saving: "+(await T(g,"#wishL small")).strip(),"50.000 ₫ of 450.000 ₫" in await T(g,"#wishL") and await I(g,"spent2(weekOf(key())).c.save")==50000);await g.click("#undo");ok("undo",await I(g,"spent2(weekOf(key())).c.save")==None)
    await think("Chair 700k",[0,1,0,0,0,0]);await g.click("#wv-need");ok("a need goes on the list",await I(g,"wants().some(i=>i.n=='Chair'&&i.c=='home')"));await g.click("#tb-3");await shot(g,"g3");ok("the trouble first, three answers",await g.locator("#trb li").count()==3);await g.click("#tx-0");ok("a free answer becomes a task",await I(g,"todays().some(t=>/west window/.test(t.title))"));await g.click("#tx-2");ok("buying goes through the questions","Quiet standing fan".lower() in (await T(g,"#wishQ")).lower() or "A quiet standing fan" in await T(g,"#wishQ"))
    st=json.loads(await g.evaluate("__s.store"));h=await dev("2027-02-02T09:00:00",st);await h.click("#r-things");ok("after thirty days it asks","Do you still want it?" in await T(h,"#wishL"));await h.locator("#wishL li:has-text('Rug') [data-m=go]").click();ok("and lets go",not "Rug" in await T(h,"#wishL"))
    # out
    await g.click("#r-out");l=await I(g,"outs().map(x=>x.n)");ok(f"{len(l)} finds, three shown",await g.locator("#outL li").count()==3);await shot(g,"g4");await h.click("#r-out");l2=await I(h,"outs().map(x=>x.n)");ok(f"past ones are gone: {len(l2)}",len(l2)<len(l) and "Design With Nature Now" not in l2)
    d=await I(g,"FINDS.map(x=>[x.n,goDay(x),x.f,x.t,(x.x||[]).includes(dt(goDay(x)).getDay())])");ok("planned only when open",all(not q[4] and (not q[2] or q[2]<=q[1]<=q[3]) for q in d));n=await g.locator("#outL b").first.inner_text();await g.locator("#outL [data-a=plan]").first.click();q=await I(g,"[...S.tasks.values()].filter(t=>/^Go to/.test(t.title)).map(t=>[t.title,t.due])");ok(f"planned: {q}",len(q)==1 and "on your list for" in await T(g,"#outL"))
    x="""Here are some finds:
| Type | Name | Place | When | Price | Why | Link |
|---|---|---|---|---|---|---|
Café | **Luia** | Độc Lập, Quận 3 | any | 40k-70k | plain and bright | https://example.com/a
- Event | Old maps | 12 Lý Tự Trọng | 3/1-20/1 | free | small room, good maps | [link](https://example.com/b)
Event | Long gone | Somewhere | 1/12-5/12 | free | over | https://example.com/c
Event | <img src=x onerror=alert(1)> | A | 9/1 | 50.000đ | b | javascript:alert(1)
Enjoy!"""
    await g.fill("#outT",x);await g.click("#outAdd");f=await I(g,"[...S.out.values()].filter(x=>x.n).map(x=>[x.k,x.n,x.f||'',x.t||'',x.p,x.u])");print("  ",f);ok("three taken, the old one not",len(f)==3 and f[1][2:5]==["2027-01-03","2027-01-20",0] and f[0][4]==40 and f[2][5]=="");ok("nothing runs from it",await g.locator("#outL img").count()==0)
    await g.locator("#outL li:has-text('Luia') [data-a=no]").click();ok("no means no",not "Luia" in await T(g,"#outL"));await g.locator("#outL li:has-text('Old maps') [data-a=plan]").click();await I(g,"done([...S.tasks.values()].find(t=>/Old maps/.test(t.title)).id)");ok("asks if it was worth it","Worth going back" in await T(g,"#outL"));await g.locator("#outL li:has-text('Old maps') [data-a=again]").click()
    await g.fill("#area","Chợ Lớn");await g.press("#area","Tab");await g.click("#outGo");ok("the question names the area","near Chợ Lớn" in await g.evaluate("__s.shared"))
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0)
    await b.close()
asyncio.run(main())
