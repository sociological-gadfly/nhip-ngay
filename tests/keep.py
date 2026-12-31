# What must survive the pantry and prep changes: old pantry lists, hand-written and bought shopping items, scores with no prep profile, no new spending from cooking.
import os,shutil,asyncio,json,datetime,re,tempfile
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
def ok(n,c): print(("ok  " if c else "BAD ")+n)
def at(d): return int(datetime.datetime.fromisoformat(d+"T12:00:00+07:00").timestamp()*1000)
OLD={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False},
  "meta/pantry":{"l":[{"id":"p1","n":"eggs","q":"10","u":"","x":""},{"id":"p2","n":"tofu","q":"2","u":"","x":"2026-12-01"},{"id":"p3","n":"something of hers","q":"","u":"","x":""}]}}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-31T09:00:00+07:00"))
    await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(OLD),"taken":"[]","bell":True,"cal":False})))
    await g.add_init_script(NAT);await g.goto("file://"+PAGE);await g.clock.run_for(1200)
    I=lambda x:g.evaluate("x=>window.__t(x)",x)
    ok("the old pantry is read as it was",await I("pantry().map(x=>x.n)")==["eggs","tofu","something of hers"] and json.loads(await g.evaluate("__s.store"))["meta/pantry"]==OLD["meta/pantry"])
    ok("food past its date is never counted as there","dau" not in await I("panHave()") and "trung" in await I("panHave()"))
    scores=await I("Object.fromEntries(DISH.map(d=>[d[0],lgi(d[0],{...meal(),w:null,tire:''})]))")
    f=os.path.join(HERE,"scores.json")
    if not os.path.exists(f): json.dump(scores,open(f,"w"),indent=0,sort_keys=True)
    ok("with no prep profile every dish scores as before",scores=={**scores,**{k:v for k,v in json.load(open(f)).items()}})
    await I("putI({id:'h1',n:'Soap',p:30000,got:false,at:1}),putI({id:'m1',n:'bought chicken',p:80000,ik:'ga',q:250,meal:1,got:true,gotAt:nw(),at:2}),putM('meal',{...meal(),d:['canhchua']}),mealBuy()")
    ok("a new recipe list keeps what was typed and what was bought",await I("S.shop.has('h1')&&S.shop.has('m1')"))
    n=await I("sumBy([...book().values()].flatMap(o=>Object.values(o))).n")
    await I("setA({id:'c1',r:'food',d:key(),at:nw(),dish:'canhchua',n:'x'},{use:recipeUse('canhchua')}),render()")
    ok("cooking adds no spending",await I("bookMemo=null,sumBy([...book().values()].flatMap(o=>Object.values(o))).n")==n)
    await b.close()
asyncio.run(main())
