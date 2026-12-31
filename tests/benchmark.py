# The benchmark: 20 dishes, plain and simplified, scored by the app's own formula.
# tests/bench.json holds the estimates (nothing was timed). Run with --table to see the results.
import os,sys,tempfile,shutil,asyncio,json,datetime,re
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
      await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('shop')");return g
    T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s);SET={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    async def shot(g,n): await g.clock.run_for(8000);await g.evaluate("document.activeElement?.blur()");await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    g=await dev("2026-12-30T09:00:00",SET);J=lambda x:I(g,x);B=json.load(open(os.path.join(HERE,"bench.json"),encoding="utf-8"))
    F={f"{n} {k}":dict(v,gear="rice" if v["gear"]=="none" else v["gear"]) for n,d in B["dishes"].items() for k,v in d.items()}
    R=await J("(()=>{const F=%s,o={},m={...meal(),gear:['rice','steam','hob']};for(const k in F){FACT['~'+k]=F[k];o[k]={n:lgi('~'+k,m),modes:MODES.filter(([x])=>!misfit('~'+k,x,m)).map(x=>x[1]),tags:traits('~'+k)};delete FACT['~'+k]}return o})()"%json.dumps(F,ensure_ascii=False))
    if "--table" in sys.argv:
      for n,d in B["dishes"].items():
        print(n,"|"," | ".join(f"{k}: {R[n+' '+k]['n']} {(R[n+' '+k]['modes'] or ['-'])[0]} h{v['prep']+v['tend']} {R[n+' '+k]['tags']}" for k,v in d.items()))
    n=lambda k:R[k]["n"];skip=[tuple(x) for x in B["disagreed"]]
    bad=[(a,b,n(a),n(b)) for a,b in B["expect"]+B["added_after_scoring"] if (a,b) not in skip and not n(a)>n(b)];ok(f"the order a cook would expect {bad}",not bad)
    ok("twenty dishes, and no simplified version scores below the plain one",len(B["dishes"])==20 and all(n(x+" s")>=n(x+" c") for x,d in B["dishes"].items() if "s" in d))
    bad=[k for k,v in F.items() if "set and leave" in R[k]["tags"] and (v["stir"] or v["tight"] or v["ret"] or v["tend"]>2)];ok(f"nothing you stand over is called set and leave {bad}",not bad)
    bad=[k for k,v in F.items() if v["stir"]>5 and set(R[k]["modes"])&{"Survival","Lazy Girl"}];ok(f"a dish you must stir isn't a lazy one {bad}",not bad)
    async def one(**kw):
      f=dict(F["Risotto c"],**kw);return await J("(()=>{FACT.z=%s;const r=lgi('z',meal());delete FACT.z;return r})()"%json.dumps(f))
    a=[await one(alone=x) for x in (0,60,360)];ok(f"unattended time costs nothing {a}",len(set(a))==1)
    a=[await one(stir=x,tend=25) for x in (0,10,25,60)];ok(f"the longer the stirring, the lower the score {a}",a[0]>a[1]>a[2]>a[3] and a[0]-a[2]>=10)
    ok("an overnight soak doesn't bar Lazy Girl, an hour's soak does",await J("(()=>{FACT.z=%s;const m={...meal(),gear:['rice','steam','hob']},r=!misfit('z','lazy',m)&&/soak/.test(misfit('ngheuhap','lazy',m));delete FACT.z;return r})()"%json.dumps(F["Overnight oats c"])))
    ok("dishes that keep say so",await J("['thitkho','cariga','suonham','khoqua','cakhoto','phoga'].every(k=>traits(k).includes('cook once, eat later'))&&!traits('ngheuhap').includes('cook once, eat later')"))
    await b.close()
asyncio.run(main())
