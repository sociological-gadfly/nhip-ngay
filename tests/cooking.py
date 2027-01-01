# Cooking modes and the Lazy Girl Index: limits before scores, one offer at most, and nothing earned by harder cooking.
import os,tempfile,shutil,asyncio,json,datetime,re
from playwright.async_api import async_playwright
from unfold import UNFOLD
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
      await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200)
      await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('shop')");return g
    T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s);SET={"meta/set":{"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False}}
    async def shot(g,n): await g.clock.run_for(8000);await g.evaluate("document.activeElement?.blur()");await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    N="2026-12-30T09:00:00";g=await dev(N,SET);J=lambda x:I(g,x)
    ok("rice cooker, steamer and gas hob to begin with",await J("meal().gear.join()")=="rice,steam,hob");await g.click("#mealGo");ok("one-pot dishes are in the running",await J("cookable(meal()).filter(d=>FACT[d[0]].gear=='hob').length")>=6)
    await J("putM('meal',{gear:['rice','steam']})")
    # facts and index
    ok("every dish has facts that add up",await J("DISH.every(d=>FACT[d[0]]&&hands(d[0])<=d[5])&&Object.keys(FACT).length==DISH.length"))
    x=await J("Object.fromEntries(DISH.map(d=>[d[0],lgi(d[0],meal())]))");print("  ",x);ok("the order from the desk test",x["comga"]>x["khoqua"]>x["tomhap"]>x["thitkho"]>x["canhchua"])
    ok("a long braise beats a short dish that needs you",await J("(()=>{FACT.b1={prep:3,tend:2,wait:0,ret:0,tight:0,wash:3,late:20,save:1,gear:'hob',task:''};FACT.b2={prep:8,tend:12,wait:0,ret:2,tight:2,wash:5,late:1,save:0,gear:'hob',task:'co'};const r=[lgi('b1',meal()),lgi('b2',meal())];delete FACT.b1;delete FACT.b2;return r[0]>r[1]+30})()"))
    ok("the points shown add up",await J("DISH.every(d=>Math.abs(100-lost(FACT[d[0]],meal()).reduce((a,b)=>a+b,0)-lgi(d[0],meal()))<=.5)"))
    # eligibility
    c=await J("(()=>{const o={};for(const g of [['rice','steam'],['rice','steam','hob']])for(const[m]of MODES)o[m+g.length]=DISH.filter(d=>!misfit(d[0],m,{...meal(),gear:g})).map(d=>d[0]);return o})()");print("  ",{k:len(v) for k,v in c.items()},c["survival2"]);ok("each mode holds everything the easier ones do",all(set(c[a+n])<=set(c[b+n]) for n in "23" for a,b in[("survival","lazy"),("lazy","adult"),("adult","goddess")]))
    ok("a high index doesn't open Survival",await J("lgi('comga',meal())>80&&/minutes|knife|raw/.test(misfit('comga','survival',meal()))&&/raw/.test(misfit('gahapsa','survival',meal()))&&!misfit('gahapsa','survival',{...meal(),never:[]})"));ok("no hob, no hob dishes, in any mode",await J("MODES.every(([m])=>/hob/.test(misfit('thitkho',m,meal())))"));ok("soaking is a limit",await J("/soak/.test(misfit('ngheuhap','survival',{...meal(),never:[]}))"))
    # the recipe cards
    R=await J("({dish:DISH,fact:FACT,card:CARD,gear:GEAR.map(g=>g[1])})");D={d[0]:d for d in R["dish"]};F=R["fact"];C=R["card"]
    NEW="comnamdauhu chaotrung trunghapnon daunon canhrong canhmongtoi phoga bunrieu cakhoto chagio".split();OLD="gahamngo thitkho canhchua canhbi chaoga cariga dauham khoqua miengaa canhcai comga suonham cahap trunghap gahapsa dauhap tomhap ngheuhap bapcaicuon catimhap damhap basahap nammhap canhmuong".split()
    WEST="bolo macch kempasta shak sausage soup".split()
    ok("the old ids are kept, ten are new, all labelled",set(D)==set(OLD+NEW+WEST) and set(C)==set(D) and all(C[k]["l"] in "TSFW" and (C[k]["l"]!="S" or C[k].get("n")) and C[k]["o"] for k in C))
    said=lambda k:(" ".join(D[k][7]+C[k]["o"])).lower()
    mins=lambda k:sum(int(m) for m in re.findall(r"(\d+) minutes",said(k).split("put the picked bones")[0].split("marinate")[0]))
    bad=[k for k in D if not (0<=F[k]["tend"] and 0<=F[k]["prep"] and F[k]["prep"]+F[k]["tend"]<=D[k][5] and C[k].get("min",0)<=D[k][5])]+[k for k in NEW if mins(k)>D[k][5]+F[k]["wait"]];ok(f"times add up {bad}",not bad)
    APP=dict(zip(["rice","steam","hob"],R["gear"]));TOOLS={"Pot","Second pot","Small pot","Pan","Bowl","Second bowl","Plate","Spoon","Fork","Chopsticks","Knife","Chopping board","Strainer"}
    bad=[k for k in NEW if not (APP[F[k]["gear"]] in C[k]["kit"] and set(C[k]["kit"])<=TOOLS|{APP[F[k]["gear"]]} and F[k]["wash"]>=C[k]["ves"]+C[k]["pre"])];ok(f"equipment exists {bad}",not bad)
    W=dict(ga="chicken",bam="pork",suon="ribs",vai="pork",ca="fish",basa="fish|basa",cakho="fish",tom="prawn",ngheu="clam|shells",trung="egg",dau="tofu",daunon="tofu",nam="mushroom",moc="wood ear",bi="pumpkin",ngo="corn",carot="carrot|roots",khoaitay="potato",khoai="sweet potato|cut everything",bapcai="cabbage",muong="greens|water spinach",cai="greens",ca2="tomato",thom="pineapple",khoqua="melon",cucai="daikon|roots",catim="aubergine",giahe="sprout",hanh="spring onion|herbs",gung="ginger",sa="lemongrass",mien="noodle",dxanh="bean",tao="dates",nuocdua="coconut water",cotdua="coconut milk",cari="curry",me="tamarind",gao="rice",mongtoi="malabar",rong="wakame",banhpho="noodle",giavipho="spice packet",hanhtay="onion",cuadong="crab",bunkho="vermicelli",banhtrang="rice paper",khoaimon="taro")
    W["khoai"]+="|cut everything";W["bi"]+="|cut everything";W["ngo"]+="|cut everything"
    W.update(my="spaghetti|pasta",nui="macaroni",bo="beef",uc="chicken",bolat="butter",margarine="margarine",phomai="cheese",botmi="flour",sotca="sauce",kem="cream",xucxich="sausage",banhmi="bread",toi="garlic",bongcai="broccoli",sua="milk")
    bad=[(k,i) for k in D for i in D[k][6] if not re.search(W[i],said(k))];ok(f"every ingredient is in a step {bad}",not bad)
    RAW={"bo","uc","ga","bam","suon","vai","ca","basa","cakho","tom","ngheu","trung","cuadong"}
    bad=[k for k in D if RAW&set(D[k][6]) and not (C[k].get("min",0)>0 and C[k].get("d"))];ok(f"raw meat, fish and eggs have a minimum time and a sign {bad}",not bad)
    bad=[k for k in NEW if not (1<=C[k]["days"]<=(1 if "gao" in D[k][6] or "cuadong" in D[k][6] else 3) and "hour" in C[k]["keep"].lower())];ok(f"storage within limits {bad}",not bad)
    bad=[k for k in NEW if not (3<=len(D[k][7])<=5 and C[k]["q"] and C[k]["err"] and C[k]["swap"] and C[k]["d"])];ok(f"new cards are complete {bad}",not bad)
    SV=NEW[:6];bad=[k for k in SV if re.search(r"knife|chop(?!stick)|slice|\bcut\b|\bfry\b|hot oil",said(k).replace("than cutting",""))];ok(f"survival dishes: no knife, no frying {bad}",not bad)
    ok("and the six fit Survival",await J("%s.every(k=>!misfit(k,'survival',{...meal(),gear:['rice','steam']}))"%json.dumps(SV)))
    ok("the four big ones fit Domestic Goddess",await J("['phoga','bunrieu','cakhoto','chagio'].every(k=>!misfit(k,'goddess',{...meal(),gear:['rice','steam','hob']}))"))
    # a week
    await g.click("#mealGo");d=await J("cookDays(meal())");print("  ",d);ok("a Lazy Girl week that all fits",len(d)==5 and await J("meal().d.every(k=>!misfit(k,'lazy',meal()))"));t=await T(g,"#mealL");ok("work and time on every line",t.count("min of work")==5 and "ready in" in t)
    await g.locator("#mealL [data-d]").nth(1).click();t=await T(g,"#mealL .eff");await g.locator("#mealL [id^=rL-] summary").click();t=await T(g,"#mealL [id^=rL-]");ok("says why: "+t[:70].replace("\n"," "),"Fits Lazy Girl" in t);await g.click("#dIdx summary");print("  ",(await T(g,"#dIdx")).replace("\n"," | "));await shot(g,"m1")
    await g.click("#mealDays");k,day=(await J("cookDays(meal())"))[1];await g.click("#dm-survival");await g.clock.run_for(300);e=await J("[cookDays(meal()),meal().off,meal().om,[...S.tasks.values()].filter(t=>t.meal).map(t=>[t.due,t.title,t.mins])]");print("  ",e);ok("one day in Survival, the rest as it was",e[2]=={day:"survival"} and len(e[0])+len(e[1])==5 and all([a[1] for a in d if a[1]!=day]))
    nk=[a for a in e[0] if a[1]==day];ok("the task followed",(not nk and not any(x[0]==day for x in e[3])) or any(x[0]==day and x[2]<=10 for x in e[3]));ok("tasks last as long as the hands-on time",all(x[2]<=20 for x in e[3]));await g.click("#toast button");ok("undone in one tap",await J("Object.keys(meal().om||{}).length")==0 and (await J("cookDays(meal())"))[1]==[k,day])
    # a week where every day is Survival
    await g.click("#mmode-survival");await g.click("#mealGo");s=await J("meal().d");t=await T(g,"#mealL");print("  survival:",s,t[:150].replace("\n"," | "));ok("only what truly fits, said plainly",len(s)==5 and await J("meal().d.every(k=>!misfit(k,'survival',meal()))"))
    await g.click("#dEff summary");await g.click("#mnever-r");await g.click("#mnever-c");await g.click("#mealGo");s=await J("meal().d");ok(f"fewer limits, still a full week: {s}",len(s)==5);await shot(g,"m2")
    await g.click("#mtire-wash");a=await J("lgi('khoqua',meal())");await g.click("#mtire-");b0=await J("lgi('khoqua',meal())");ok("what tires you changes the index",a<b0);await g.click("#dW summary");await g.locator("#mw-0").fill("50");await g.locator("#mw-0").dispatch_event("change");w=await J("weights(meal())");ok(f"own weights add up to 100: {[round(v) for v in w]}",abs(sum(w)-100)<.01 and w[0]>30)
    # offers
    async def week(tasks,ask=None,mode="lazy"):
      s=dict(SET);s["meta/meal"]={"mode":mode,"d":["cariga","dauhap"] if mode=="adult" else ["khoqua","dauhap"],"day":"2026-12-30","days":{("cariga" if mode=="adult" else "khoqua"):"2026-12-30","dauhap":"2027-01-02"},"n":6,"b":1000000}
      for i,(due,mins) in enumerate(tasks): s[f"tasks/t{i}"]={"id":f"t{i}","title":f"Thing {i}","mins":mins,"due":due,"at":i,"spent":0,"tag":"","time":None,"rep":None,"big":False}
      if ask: s["meta/ask"]={"d":"2026-12-30","st":"done",**ask}
      g=await dev(N,s);return g
    g=await week([("2026-12-30",60)]);J=lambda x:I(g,x);ok("an ordinary day, no offer",await J("lighter()")==None)
    g=await week([("2026-12-30",120),("2026-12-30",150),("2026-12-30",120)]);J=lambda x:I(g,x);x=await J("lighter()");print("  ",x);await g.evaluate("__go('bep')");t=await T(g,"#lite");print("  ",t.replace("\n"," | "));ok("a full day is offered something lighter, and told it may be fine",x and "may be fine" in t and "energy" not in t and await J("meal().d.includes('khoqua')"));await shot(g,"m3")
    await g.click("#lite [data-l=no]");ok("Keep it ends it",not await vis(g,"#lite") and await J("lighter()")==None and await J("meal().d.includes('khoqua')"))
    g=await week([("2026-12-30",30)],{"e":0});J=lambda x:I(g,x);await g.evaluate("__go('bep')");ok("told that she's tired","You said you're tired" in await T(g,"#lite"));await g.click("#lite [data-l=yes]");d=await J("[cookDays(meal()),meal().om]");ok(f"the lighter dish took the day: {d}",d[0][0][1]=="2026-12-30" and d[0][0][0]!="khoqua" and not await vis(g,"#lite"))
    g=await week([("2026-12-30",400)],{"e":0});J=lambda x:I(g,x);await J("putMeal({hint:false})");ok("and the offers can be switched off",await J("lighter()")==None)
    # nothing is earned by harder cooking
    g=await week([]);J=lambda x:I(g,x);r=await J("(()=>{const o=[];for(const k of ['nammhap','thitkho']){const s0=steps();S.days.set('2026-12-2'+o.length,{x:{t:'Cook '+dishOf(k)[1],at:1,e:hands(k),a:hands(k)}});o.push(steps()-s0)}return o})()");ok(f"an easy and a hard dish count the same: {r}",r==[1,1])
    src=open(PAGE,encoding="utf-8").read();a=src[src.index("const MODES="):src.index("const takeLight")].lower();ok("no scolding, no praise for effort",not re.search(r"\b(should|lazy again|good girl|proud|well done|at least you|only managed|failed|excuse)\b",a))
    await b.close()
asyncio.run(main())
