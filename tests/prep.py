# Preparation: more jobs never score higher, turning it off changes nothing, every dish is listed, shortcuts keep their safety lines.
import os,shutil,asyncio,json,datetime,re,tempfile
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
def ok(n,c): print(("ok  " if c else "BAD ")+n)
def at(d): return int(datetime.datetime.fromisoformat(d+"T12:00:00+07:00").timestamp()*1000)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-31T09:00:00+07:00"))
    await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps({"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}),"taken":"[]","bell":True,"cal":False})))
    await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200)
    I=lambda x:g.evaluate("x=>window.__t(x)",x);off="{...meal(),av:{c:0,p:0,w:0,r:0,x:0,a:0}}"
    ok("every dish has its jobs listed",await I("DISH.every(d=>PREP[d[0]])&&Object.keys(PREP).length==DISH.length"))
    bad=await I("Object.entries(PREP).flatMap(([k,p])=>['c','p','w','r'].flatMap(j=>jobList(k,j).filter(i=>!(i in dishOf(k)[6])).map(i=>k+':'+i)))");ok(f"each job names an ingredient of that dish {bad}",not bad)
    ok("turned off, the score is as before",await I(f"DISH.every(d=>ease(d[0],{off})==lgi(d[0],{off}))"))
    ok("more chopping never scores higher",await I("DISH.every(d=>ease(d[0],{...meal(),av:{c:2}})<=ease(d[0],{...meal(),av:{c:1}}))"))
    ok("a dish with nothing to chop isn't moved by it",await I("ease('trunghapnon',{...meal(),av:{c:2}})==ease('trunghapnon',{...meal(),av:{c:0}})"))
    ok("modes don't change",await I("DISH.every(d=>MODES.every(([x])=>misfit(d[0],x,meal())==misfit(d[0],x,{...meal(),av:{c:0,p:0,w:0,r:0,x:0,a:0}})))"))
    ok("a fiddly dish loses more than a simple one",await I("prepCost('chagio',meal())>prepCost('canhrong',meal())+15"))
    t=await I("prepBox('gahapsa')+prepBox('tomhap')");ok("shortcuts say the cost and keep the safety lines","may cost more" in t and "done when" in t and "wash the scissors" in t and "Don't rinse raw" in t)
    ok("done-when lines are all still there",await I("DISH.filter(d=>CARD[d[0]]?.d).length")>=25)
    await g.evaluate("__go('shop')");await g.clock.run_for(900)
    await g.evaluate("window.__t(\"room='food',putM('meal',{...meal(),d:['canhchua','nammhap']}),openD='canhchua',render()\")");await g.clock.run_for(900)
    await g.evaluate("for(const i of['rP-canhchua','dEff']){const e=document.getElementById(i);if(e)e.open=true}");await g.clock.run_for(300)
    ok("the recipe shows it",await g.locator("#rP-canhchua").count()==1 and "chop 3" in await g.inner_text("#rP-canhchua"))
    await g.select_option("#av-c","0");await g.clock.run_for(900);ok("the choice is kept",await I("meal().av.c")==0)
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")<=0)
    await g.locator("#rP-canhchua").evaluate("e=>{e.open=true;e.scrollIntoView()}");await g.clock.run_for(8000);await g.screenshot(path="/tmp/prep.png")
    await b.close()
asyncio.run(main())
