# The house you choose, the focus timer, water, the prompts and the gate's settings.
import os,tempfile,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},apps(){return JSON.stringify([{p:'v',n:'Video',on:true},{p:'m',n:'Mail',on:false}])},block(p,o){st.block=p+o;k()},gate(v){st.gate=v;k()},askUse(){st.use=true;k();__perm()},askOver(){st.over=true;k();__perm()},info(){},share(t){st.shared=t;k()},alive(){").replace("cal:st.cal}","cal:st.cal,use:!!st.use,over:!!st.over,gate:st.gate!==false}")
# a copy of the page that lets the test look inside
_s=open(PAGE,encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
async def main():
  I=lambda g,x:g.evaluate("x=>window.__t(x)",x)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"]);t0=datetime.datetime.fromisoformat("2026-12-30T08:50:00+07:00")
    async def dev(seed=None,when=t0,dark=False,w=412):
      c=await b.new_context(viewport={"width":w,"height":892},timezone_id="Asia/Ho_Chi_Minh",color_scheme="dark" if dark else "light");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=when)
      if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200);await g.evaluate("""document.querySelector('#dExt').open=true;{const c=document.querySelector('[data-x=ext]');c.checked||c.click()}""");await g.clock.run_for(300);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);return g
    g=await dev();T=lambda i:g.inner_text(i);ok=lambda n,c:print("ok " if c else "BAD",n)
    async def finish(n):
      for i in range(n): await g.evaluate("__go('may')") if i==0 else None;await g.fill("#box",f"Thing {i} 5m today");await g.press("#box","Enter");await g.locator("#today .ck").first.click()
    kept=lambda:I(g,'[...S.home.keys()].sort().join()');ok("Today is in the control room",await g.is_visible("#now") and not await g.is_visible("#house"));await g.evaluate("__go('front')");await g.clock.run_for(200);ok("house on the first tab",await g.is_visible("#house") and await g.is_visible("#in"))
    ok("extras hidden",not any([await g.is_visible(x) for x in ["#strip","#rhy","#dTidy"]]));ok("tells how far: "+await T("#prog"),"3 more things" in await T("#prog"))
    await finish(3);ok("told on the third: "+await T("#tmsg"),"waiting at home" in await T("#tmsg"));await g.evaluate("__go('front')");await g.clock.run_for(200);ok("three to choose from",await g.locator("#gift button").count()==3);a=await T("#gift");g=await dev(json.loads(json.loads(await g.evaluate("sessionStorage.s"))["store"]),t0+datetime.timedelta(minutes=2));await g.evaluate("__go('front')");await g.clock.run_for(200);ok("same three after a reload",a==await T("#gift"))
    await g.locator("#gift button").first.click();ok("chosen: "+await T("#tmsg"),await I(g,'S.home.size')==1 and not await g.locator("#gift button").count());one=await kept()
    await g.click("#undo");ok("undo brings the choice back",await g.locator("#gift button").count()==3 and await I(g,'S.home.size')==0);await g.locator("#gift button").nth(1).click();one=await kept()
    await finish(2);await g.evaluate("__go('front')");await g.clock.run_for(200);ok("not too soon: "+await T("#prog"),await g.locator("#gift button").count()==0 and "1 more thing" in await T("#prog"));await finish(1);await g.evaluate("__go('front')");await g.clock.run_for(200);ok("then again",await g.locator("#gift button").count()==3)
    await g.evaluate("__go('uom')");ok("focus page",not await g.is_visible("#now") and await g.is_visible("#pomGo"))
    await g.fill("#pomF","2");await g.press("#pomF","Tab");await g.fill("#pomB","1");await g.press("#pomB","Tab");await g.click("#pomGo");await g.clock.run_for(30000);print("run:",await T("#pomT"),await T("#pomGo"),await T("#pomS"),await g.evaluate("__s.pom"))
    await g.clock.run_for(91000);print("end:",await T("#tmsg"),"|",await T("#pomS"),await T("#pomN"));await g.clock.run_for(62000);n0=await I(g,'steps()')
    await g.click("#pomGo");await g.clock.run_for(20000);await g.evaluate("(()=>{__s.taken=JSON.stringify([{k:'stop',at:Date.now()-1000}]);__resume()})()");await g.clock.run_for(130000);ok("ended at the gate: stopped, nothing grew",await I(g,'steps()')==n0 and await I(g,'S.pom.at')==0 and await T("#pomGo")=="Resume seedling" and await I(g,"S.pom.r")=="lai")
    ok("gate asks for both",await g.is_visible("#gU") and await g.is_visible("#gO"));await g.click("#gU");await g.click("#gO");ok("gate: "+(await T("#gateS"))[:40],not await g.locator("#gateP button").count() and await g.is_checked("#gateOn"));await g.click("#dApps summary");await g.click("#appL [data-p=m]");ok("app marked",await g.evaluate("__s.block")=="mtrue")
    await g.evaluate("__go('than')");await g.clock.run_for(200);await g.click("#waGo");print("water:",await T("#tmsg"),await T("#waN"));await g.click("#undo");print("undo:",await T("#waN"));n1=await I(g,'steps()')
    for i in range(8): await g.click("#waGo")
    ok("the water aim counts once",await I(g,'steps()')==n1+1);await g.click("#waGo");ok("and not more",await I(g,'steps()')==n1+1);await I(g,"(()=>{for(const k of Object.keys(S.water.get(key())))log(k,null,key(),'water');render()})()");await g.click("#waGo");await g.clock.run_for(800)
    rem=await g.evaluate("JSON.parse(__s.remind).filter(x=>x.ch=='water').map(x=>[new Date(x.at).toTimeString().slice(0,5),x.text])");print("remind:",rem[:3],len(rem))
    ok("no prompts on Home",not await g.is_visible("#dAI"));await g.evaluate("__go('khac')");await g.click("#dAI summary");ok("prompts under More",await g.locator("#goals button").count()==5)
    for q in range(5):
      await g.click(f"#go-{q}");m=await g.locator("#prs li").count()
      for i in range(m):
        await g.click(f"#p-{i}");t=await g.input_value("#pr");assert "{" not in t and "undefined" not in t and len(t)>120,t
    await g.click("#prGo");ok("prompt handed over",await g.evaluate("__s.shared")==t)
    n2=await I(g,'S.tasks.size');await g.fill("#ans","Here is a plan for today:\n\n1. **Read one paper** 30m today #research\n- Email the school 10m tomorrow\nThis works because it is small.\nDoes this fit?\n- [ ] Stretch 10m every day");await g.click("#ansGo");ok("only task lines come back",await I(g,'S.tasks.size')==n2+3);print("  ",await I(g,'[...S.tasks.values()].slice(-3).map(toLine)'))
    await g.evaluate("__go('may')")
    # from the widgets while the app was closed: a whole session, one stopped early, two glasses
    await g.evaluate("(()=>{const n=Date.now(),m=6e4;__s.taken=JSON.stringify([{k:'pom',f:25,b:5,at:n-90*m},{k:'w',at:n-80*m},{k:'pom',f:25,b:5,at:n-50*m},{k:'stop',at:n-40*m},{k:'w',at:n-5*m},{k:'pom',f:25,b:5,at:n-3*m}]);__resume()})()");await g.clock.run_for(900)
    print("widgets:",await T("#pomN"),await T("#waN"),"| still running:",await T("#pomT"),await g.evaluate("__s.water"));f0=await kept()
    st0=await I(g,'steps()');await g.clock.fast_forward(259200000);await g.evaluate("__resume()");await g.clock.run_for(500);ok("three days away, nothing lost",f0==await kept()==one and await I(g,'steps()')>=st0)
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0)
    # everything chosen: every piece can be reached, and the house then says so
    print("all:",await I(g,"(()=>{let n=0;S.home.clear();S.h2={g:0,b:0};for(let i=0;i<60;i++){const o=offers();if(!o.length)break;if(new Set(o.map(x=>x[0])).size!=o.length)return'twice';S.home.set(o[o.length-1][0],{at:1});n++}return n+' of '+ITEMS.length})()"))
    days={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    for i in range(30):
      d=(datetime.date(2026,12,29)-datetime.timedelta(i)).isoformat();at=int(datetime.datetime.fromisoformat(d+"T09:00:00+07:00").timestamp()*1000);days["days/"+d]={"d":d,"i":{**{f"r{j}":{"t":"Read","g":"","e":10,"a":0,"at":at,"r":1} for j in range(2)},**{f"p{j}":{"t":"Focus","p":1,"g":"","e":25,"a":25,"at":at} for j in range(1)}}};days["water/"+d]={"i":{f"w{j}":at for j in range(5)}}
    old=await dev(days);T2=await I(old,"[S.home.size,S.h2.g,gifts().ready]");ok(f"an older house keeps its things {T2}",T2[0]>10 and T2[0]==T2[1] and T2[2]==0)
    for n,w,dark,when,wd in[("home-day",412,False,t0,412),("home-night",412,True,t0.replace(hour=19,minute=40),412),("home-pc",1200,False,t0,1200),("focus-pc",1200,False,t0,1200)]:
      g=await dev(days,when,dark,wd);await g.evaluate("__go('uom')" if n=="focus-pc" else "__go('front')");await g.clock.run_for(8000);await g.evaluate("scrollTo(0,0)");await g.screenshot(path=f"/tmp/{n}.png")
    await b.close()
asyncio.run(main())
