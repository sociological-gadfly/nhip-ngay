# The house: does it grow from routines, focus and water, and does nothing ever leave?
import os,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},alive(){")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"]);t0=datetime.datetime.fromisoformat("2026-12-30T08:50:00+07:00")
    async def dev(seed=None,when=t0,dark=False,w=412):
      c=await b.new_context(viewport={"width":w,"height":892},timezone_id="Asia/Ho_Chi_Minh",color_scheme="dark" if dark else "light");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=when)
      if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT);await g.goto("file://"+PAGE);await g.clock.run_for(1200);return g
    g=await dev();T=lambda i:g.inner_text(i)
    print("tabs:",await g.is_visible("#now"),await g.is_visible("#house"));await g.fill("#box","Read 30m every day 09:00");await g.press("#box","Enter");await g.locator("#today .ck").first.click();print("routine:",await T("#tmsg"))
    await g.click("#n-home");print("tabs:",await g.is_visible("#now"),await g.is_visible("#house"));print("grow:",(await T("#grow")).replace("\n"," "))
    await g.fill("#pomF","2");await g.press("#pomF","Tab");await g.fill("#pomB","1");await g.press("#pomB","Tab");print("len:",await T("#pomT"));await g.click("#pomGo");await g.clock.run_for(30000);print("run:",await T("#pomT"),await T("#pomGo"),await T("#pomS"),await g.evaluate("__s.pom"))
    await g.clock.run_for(91000);print("end:",await T("#tmsg"),"|",await T("#pomS"),await T("#pomN"));await g.clock.run_for(62000);print("idle:",await T("#pomGo"),await T("#pomT"))
    await g.click("#pomGo");await g.clock.run_for(20000);await g.click("#pomGo");print("stopped early:",await T("#pomN"))
    await g.click("#waGo");print("water:",await T("#tmsg"),await T("#waN"));await g.click("#undo");print("undo:",await T("#waN"));await g.click("#waGo");await g.clock.run_for(800)
    rem=await g.evaluate("JSON.parse(__s.remind).filter(x=>x.ch=='water').map(x=>[new Date(x.at).toTimeString().slice(0,5),x.text])");print("remind:",rem[:7],len(rem))
    # from the widgets while the app was closed: a whole session, one stopped early, two glasses
    await g.evaluate("(()=>{const n=Date.now(),m=6e4;__s.taken=JSON.stringify([{k:'pom',f:25,b:5,at:n-90*m},{k:'w',at:n-80*m},{k:'pom',f:25,b:5,at:n-50*m},{k:'stop',at:n-40*m},{k:'w',at:n-5*m},{k:'pom',f:25,b:5,at:n-3*m}]);__resume()})()");await g.clock.run_for(900)
    print("widgets:",await T("#pomN"),await T("#waN"),"| still running:",await T("#pomT"),await g.evaluate("__s.water"));f0=await T("#grow")
    await g.clock.fast_forward(259200000);await g.evaluate("__resume()");await g.clock.run_for(500);print("three days away, same or more:",f0.split("\n")[1:2],(await T("#grow")).split("\n")[1:2],await T("#waN"))
    await g.click("#n-day");await g.click("#dDone summary") if await g.is_visible("#dDone") else None;print("rhythm excludes focus:",await g.evaluate("document.querySelector('#learn').textContent"));print("wide",await g.evaluate("document.documentElement.scrollWidth-innerWidth"))
    days={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    for i in range(30):
      d=(datetime.date(2026,12,29)-datetime.timedelta(i)).isoformat();at=int(datetime.datetime.fromisoformat(d+"T09:00:00+07:00").timestamp()*1000);days["days/"+d]={"d":d,"i":{**{f"r{j}":{"t":"Read","g":"","e":10,"a":0,"at":at,"r":1} for j in range(2)},**{f"p{j}":{"t":"Focus","p":1,"g":"","e":25,"a":25,"at":at} for j in range(1)}}};days["water/"+d]={"i":{f"w{j}":at for j in range(5)}}
    for n,w,dark,when,wd in[("home-day",412,False,t0,412),("home-night",412,True,t0.replace(hour=19,minute=40),412),("home-pc",1200,False,t0,1200)]:
      g=await dev(days,when,dark,wd);await g.click("#n-home");await g.click("#waGo");await g.clock.run_for(8000);await g.evaluate("scrollTo(0,0)");await g.screenshot(path=f"/tmp/{n}.png")
    await b.close()
asyncio.run(main())
