# The ledger: old records read once, balances that add up, transfers and savings that aren't spending, refunds, splits, edits, two devices.
import os,shutil,asyncio,json,datetime,re,tempfile
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
def ok(n,c): print(("ok  " if c else "BAD ")+n)
def at(d): return int(datetime.datetime.fromisoformat(d+"T12:00:00+07:00").timestamp()*1000)
OLD={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False},
  "spend/2026-12":{"d":"2026-12","i":{"o1":{"n":"Rice","p":180000,"c":"food","at":at("2026-12-20")},"o2":{"n":"For a chair","p":50000,"c":"save","at":at("2026-12-21")},"o3":{"n":"Book","p":90000,"c":"learn","at":at("2026-12-28")},"o4":None}}}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    I=lambda g,x:g.evaluate("x=>window.__t(x)",x)
    async def tick(g,ms=900): await g.clock.run_for(ms);await g.wait_for_timeout(50)
    async def dev(seed):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-31T09:00:00+07:00"))
      await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT);await g.goto("file://"+PAGE);await tick(g,1200)
      for q in("#askNo","#cashNo"):
        await g.evaluate(f"document.querySelector('{q}')?.click()");await tick(g,300)
      await g.evaluate("__go('shop')");await g.evaluate("__go('tien')");await tick(g);return g
    async def store(g): return json.loads(await g.evaluate("__s.store"))
    spent=lambda g:I(g,"bookMemo=null,sumBy([...book().values()].flatMap(o=>Object.values(o))).n")
    bal=lambda g:I(g,"bookMemo=null,Object.fromEntries([...balances()].map(([k,v])=>[S.acct.get(k).n,v]))")
    async def fold(g,i):
      if not await g.locator("#"+i).evaluate("e=>e.open"): await g.click(f"#{i} > summary");await tick(g)
    async def account(g,n,t,o):
      await fold(g,"dAc");await g.fill("#acN",n);await g.select_option("#acB form[data-ac=new] select",t);await g.fill("#acO",o);await g.press("#acO","Enter");await tick(g)
    async def quick(g,t): await g.fill("#spendBox",t);await g.press("#spendBox","Enter");await tick(g)

    g=await dev(OLD);before=await store(g)
    ok("opening writes nothing new",not [k for k in before if k.startswith(("tx/","acct/"))])
    ok("old spending is read, money put aside isn't spending",await spent(g)==270000)
    await account(g,"Cash","cash","1tr");await account(g,"Bank","bank","5tr")
    ok("old records don't move the balances",await bal(g)=={"Cash":1000000,"Bank":5000000})
    ok("a copy from before is kept",bool(await g.evaluate("localStorage.getItem('nhip-before-ledger')")))

    await quick(g,"coffee 45k");await quick(g,"taxi 80k @bank");ok("paid from the usual account unless said",await bal(g)=={"Cash":955000,"Bank":4920000} and await spent(g)==395000)
    await quick(g,"tea 10k @nowhere");ok("an unknown account adds nothing",await spent(g)==395000)
    await fold(g,"dLg");await g.click("#lg-move");await tick(g)
    f=g.locator("form[data-new=move]");await f.locator("[name=a]").fill("500k");await f.locator("[name=from]").select_option(label="Bank");await f.locator("[name=to]").select_option(label="Cash");await f.locator("[name=fee]").fill("5k");await f.locator("button.btn").click();await tick(g)
    ok("a transfer isn't spending, its fee is",await bal(g)=={"Cash":1455000,"Bank":4415000} and await spent(g)==400000)
    await g.click("#lg-in");await tick(g);f=g.locator("form[data-new=in]");await f.locator("[name=n]").fill("Pay");await f.locator("[name=a]").fill("8tr");await f.locator("[name=to]").select_option(label="Bank");await f.locator("button.btn").click();await tick(g)
    ok("income",(await bal(g))["Bank"]==12415000 and await spent(g)==400000)

    # split, edit, date, refund
    await quick(g,"market 300k");tid=await I(g,"allTx().find(x=>x.n=='market').id")
    async def edit(i,**k):
      await I(g,"lgEd='',render()");await tick(g);await I(g,f"openTx('{i}')");await tick(g);f=g.locator(f"form[data-tx='{i}']")
      for n,v in k.items():
        e=f.locator(f"[name={n}]")
        if await e.evaluate("e=>e.tagName")=="SELECT": await e.select_option(v)
        else: await e.fill(v)
      await f.locator("button.btn").first.click();await tick(g)
    await edit(tid,split="100k furniture and home, 50k hobbies");c=await I(g,"sumBy([S.tx.get('%s')].map(v=>({...v,p:v.a}))).c"%tid);ok(f"split adds up: {c}",sum(c.values())==300000 and c["home"]==100000 and c["hobby"]==50000)
    await edit(tid,split="400k hobbies");ok("parts can't exceed the whole",await I(g,f"S.tx.get('{tid}').lines.length")==3)
    await edit(tid,a="320k",d="2026-12-30");v=await I(g,f"S.tx.get('{tid}')");ok("corrected amount and date, split kept exact",v["a"]==320000 and sum(l["p"] for l in v["lines"])==320000 and datetime.datetime.fromtimestamp(v["at"]/1000,datetime.timezone(datetime.timedelta(hours=7))).day==30)
    ok("an entry moved to before the account opened leaves its balance",(await bal(g))["Cash"]==1455000)
    await edit(tid,d="2026-12-31");ok("and back",(await bal(g))["Cash"]==1135000)
    async def refund(n):
      await I(g,f"openTx('{tid}')");await tick(g);await g.fill(f"form[data-tx='{tid}'] [name=back]",n);await g.click(f"form[data-tx='{tid}'] [data-lg=refund]");await tick(g)
    s0=await spent(g);await refund("20k");ok("a refund comes off spending and goes back",await spent(g)==s0-20000 and (await bal(g))["Cash"]==1155000)
    await I(g,f"lgEd=''");await refund("999k");ok("never more than was paid",await spent(g)==s0-20000)
    await edit(tid,a="10k");ok("can't shrink below the refund",await I(g,f"S.tx.get('{tid}').a")==320000)
    s1,b1=await spent(g),await bal(g);await I(g,"lgEd='',render()");await I(g,f"openTx('{tid}')");await tick(g);await g.click(f"form[data-tx='{tid}'] [data-lg=del]");await tick(g);ok("deleting a purchase takes its refund too",await spent(g)==s1-300000 and (await bal(g))["Cash"]==b1["Cash"]+300000)
    await g.click("#undo");await tick(g);ok("and undo brings both back",await spent(g)==s1 and await bal(g)==b1)
    ok("the books add up",sum((await bal(g)).values())==6000000+8000000-await I(g,"allTx().filter(x=>x.k=='out'&&x.from).reduce((a,x)=>a+x.a,0)")+20000)

    # old entries: edit and delete without touching what was there
    await edit("o3",a="95k");s=await store(g);ok("an old entry is corrected on top",s["tx/o3"]["a"]==95000 and s["spend/2026-12"]["i"]["o3"]["p"]==90000 and await I(g,"bookMemo=null,spFind('o3')[2].p")==95000)
    n=await spent(g);await I(g,"openTx('o1')");await tick(g);await g.click("form[data-tx=o1] [data-lg=del]");await tick(g);ok("deleted",await spent(g)==n-180000);await g.click("#undo");await tick(g);ok("and undone, counted once",await spent(g)==n)
    # the same purchase from two places is one entry
    await I(g,"putI({id:'z',n:'Soap',p:30000,c:'home',got:true,gotAt:nw()}),bought(S.shop.get('z'),true),bought(S.shop.get('z'),true),1");await tick(g);ok("ticked twice, counted once",await spent(g)==n+30000);v=await I(g,"S.tx.get('sz')");ok("marked as an estimate",v["est"]==1);await edit("sz",a="28k");ok("until corrected",not (await I(g,"S.tx.get('sz')")).get("est") and await spent(g)==n+28000)
    ok("whole đồng only",await I(g,"allTx().every(x=>Number.isInteger(x.a))"))
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    await g.locator("#acLine").scroll_into_view_if_needed();await tick(g,8000);await g.screenshot(path="/tmp/lg.png")

    # two devices: the newer copy of one entry wins, whichever way round they meet
    r=await I(g,"""(()=>{const a={'~m':{'tx/q':100},'tx/q':{k:'out',a:1}},b={'~m':{'tx/q':200},'tx/q':{k:'out',a:2}};return[merge2(a,b)['tx/q'].a,merge2(b,a)['tx/q'].a]})()""");ok("the newer edit wins",r==[2,2])
    st=await store(g);h=await dev(st);ok("another device reads the same balances and totals",await bal(h)==await bal(g) and await spent(h)==await spent(g))
    await b.close()
asyncio.run(main())
