# Runs the page in Chrome with a stand-in for the phone. Needs: pip install playwright, and Google Chrome.
import os,shutil
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
import asyncio,json,datetime
from playwright.async_api import async_playwright
from unfold import UNFOLD
NAT='''(()=>{try{localStorage['nhip-view']??='may'}catch{}const st=window.__s=JSON.parse(sessionStorage.s||'{"store":"{}","taken":"[]","bell":false,"cal":false}');const k=()=>sessionStorage.s=JSON.stringify(st);
window.Native={load:()=>st.store,save:t=>{st.store=t;k()},remind:t=>{st.remind=t;k()},widget:t=>{st.widget=t;k()},taken:()=>{const v=st.taken;st.taken="[]";k();return v},state:()=>JSON.stringify({bell:st.bell,cal:st.cal}),askBell(){st.bell=true;k();__perm()},askCal(){st.cal=true;k();__perm()},copy:t=>{st.clip=t;k()},addWidget:()=>true,bar(){},alive(){st.alive=(st.alive||0)+1;k()},check(now){st.checks=(st.checks||0)+1;setTimeout(()=>__update(JSON.stringify(st.fresh||{state:"none"})),50)},update(){st.updated=true;k()},downloads(){},shop(){},calendars:()=>"[]",
calendar:(a,b)=>JSON.stringify(st.cal?[{id:"9-1",status:"confirmed",summary:"Sample call",start:{dateTime:"2026-12-30T10:00:00+07:00"},end:{dateTime:"2026-12-30T11:30:00+07:00"}},{id:"9-2",status:"confirmed",summary:"All day thing",start:{date:"2026-12-30"},end:{date:"2026-12-31"}}]:[])}})()'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def page(when,dark=False,seed=None):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh",color_scheme="dark" if dark else "light")
      g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":True})))
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE+"");await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}");await g.clock.run_for(1200);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);return g
    g=await page("2026-12-30T08:50:00");await g.click("#planArea > summary");await g.click("#askNo");await g.clock.run_for(300)
    print("first:",(await g.inner_text("#now")).replace("\n"," / "), "| setup",await g.is_visible("#setup"),"| idea",(await g.inner_text("#idea"))[:60].replace("\n"," "))
    
    await g.click("#sBell");await g.click("#sCal");await g.clock.run_for(300);print("setup hidden",not await g.is_visible("#setup"))
    for c in ["research","moving","quiet"]: await g.click(f"#chips [data-c={c}]")
    await g.click("#careOk");print("idea:",(await g.inner_text("#ideaBox")).replace("\n"," | "))
    await g.click("#iNo");print("next:",(await g.inner_text("#ideaBox")).replace("\n"," | "));await g.click("#iAdd");print("after add visible",await g.is_visible("#idea"))
    for l in ["Read Bronfenbrenner 45m today #research","Reply to trainer 10m today 14:00 #admin","Wake check 5m tomorrow 07:00"]:
      await g.fill("#box",l);await g.press("#box","Enter")
    await g.clock.run_for(1000)
    f=await g.evaluate("[JSON.parse(__s.remind),JSON.parse(__s.widget)]")
    hh=lambda a:datetime.datetime.fromtimestamp(a/1000,datetime.timezone(datetime.timedelta(hours=7))).strftime("%d %H:%M")
    print(len(f[0]),[ (hh(x["at"]),x["ch"],x["title"]) for x in f[0][:7]]);print("\n".join(f'{hh(x["at"])} {x["k"]}: {x["t"]} / {x["y"]} [{ (x.get("alt") or {}).get("t")}]' for x in f[1]))
    rid=f[1][0]["id"];await g.evaluate(f"(()=>{{const q=__s;q.taken=JSON.stringify([{{id:'{rid}',at:Date.now()-60000}}]);__resume()}})()");await g.clock.run_for(600);print("taken ->",await g.inner_text("#tmsg"),"|",await g.inner_text("#doneN"),"|",await g.inner_text("#nt"))
    await g.locator("#today .tt:has-text('Reply to trainer')").first.click();await g.click("#today [data-do=start]");await g.clock.run_for(1000);print("rest rem:",await g.evaluate("JSON.parse(__s.remind).filter(x=>x.ch=='rest').length"),await g.evaluate("JSON.parse(__s.widget).map(x=>x.k+':'+x.y)"))
    await g.click("#dSync > summary");await g.click("#dSafe summary");await g.click("#copy");bk=await g.evaluate("__s.clip");n=await g.locator("#today .tt").count()
    await g.fill("#mess",bk);await g.click("#restore");print("restore",await g.inner_text("#tmsg"),n==await g.locator("#today .tt").count());await g.fill("#mess","nope");await g.click("#restore");print(await g.inner_text("#tmsg"))
    await g.reload();await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}");await g.clock.run_for(1200);print("reload",n==await g.locator("#today .tt").count(), await g.evaluate("document.documentElement.scrollWidth-innerWidth"))
    # updates
    await g.click("#dUp summary");await g.click("#upLook");await g.clock.run_for(200);print("newest:",await g.inner_text("#upSay"),"| banner",await g.is_visible("#upd"))
    await g.evaluate("__s.fresh={state:'ready',note:'<b>Softer</b> colours.'}");await g.click("#upLook");await g.clock.run_for(200);print("ready:",(await g.inner_text("#upd")).replace("\n"," | "));await g.click("#updGo");print("taken:",await g.evaluate("__s.updated"),"alive",await g.evaluate("__s.alive"))
    # patterns
    seed={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"cal":True,"care":["research"],"no":[]}}
    for i in range(1,8):
      d=(datetime.date(2026,12,30)-datetime.timedelta(i)).isoformat();it={}
      for j,(t,gg,h) in enumerate([("Read notes","research",20),("Read more","research",20)]+([("Water plants","",7)] if i<5 else [])): it[f"x{j}"]={"t":t+("" if t=="Water plants" else str(i)),"g":gg,"e":15,"a":0,"at":int(datetime.datetime.fromisoformat(d+f"T{h:02}:20:00+07:00").timestamp()*1000)}
      seed["days/"+d]={"d":d,"i":it}
    g=await page("2026-12-30T18:20:00",True,seed);await g.click("#planArea > summary");await g.click("#askNo");await g.clock.run_for(300);print("learned:",(await g.inner_text("#ideaBox")).replace("\n"," | "));await g.click("#iNo");print("then:",(await g.inner_text("#ideaBox")).replace("\n"," | "))
    await g.click("#dSet summary");
    await b.close()
asyncio.run(main())
