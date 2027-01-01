# The house in rooms: three tabs, the incubator and its grove, the tea tray, keepsakes, belongings, the pantry, the four monitors and the Sunday tapes.
import os,shutil,re,asyncio,json,datetime
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py"),encoding="utf8").read(),re.S).group(1)
src=open(PAGE,encoding="utf8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");k=src.rindex("}\n</script>");TMP="/tmp/rooms-page.html";open(TMP,"w",encoding="utf8").write(src[:k]+";window.__t=x=>eval(x)\n"+src[k:])
ms=lambda d,h,m=0:int(datetime.datetime.fromisoformat(f"{d}T{h:02}:{m:02}:00+07:00").timestamp()*1000)
ok=lambda n,c:print("ok " if c else "BAD",n)
SET={"wake":"06:00","wind":"22:00","brk":50,"care":[],"no":[],"cal":False,"glasses":8,"guests":False}
def old():
    o={"meta/set":SET,"meta/h2":{"g":2,"b":0},"home/chair":{"at":1},"home/lamp":{"at":1},"meta/pantry":{"l":[{"id":"p1","n":"eggs","q":"6","u":"","x":"2027-01-20","at":ms("2027-01-01",9)}]},"out/o1":{"n":"A café by the canal","k":"ca","at":1,"o":"tt"}}
    o["days/2026-12-30"]={"d":"2026-12-30","i":{**{f"pom{ms('2026-12-30',8+i)}":{"t":"Focus","p":1,"g":"","e":25,"a":25,"at":ms("2026-12-30",8+i,25)} for i in range(3)},"c1":{"t":"Slow afternoon at a café","g":"friends","e":60,"at":ms("2026-12-30",16),"o":"tt"}}}
    for d in ["2026-12-30","2026-12-31"]:o["water/"+d]={"d":d,"i":{f"w{i}":ms(d,8+i) for i in range(8)}}
    return o
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(when,seed=None,phone=True,view=None):
      c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if phone:
        await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed or {}),"taken":"[]","bell":True,"cal":False})));await g.add_init_script(NAT.replace("'may'","'front'")+UNFOLD)
      else: await g.add_init_script("if(!localStorage.nhip)localStorage.nhip="+json.dumps(json.dumps(seed or {})))
      await g.goto("file://"+TMP);await g.clock.run_for(1200);return g
    I=lambda g,x:g.evaluate("x=>window.__t(x)",x);tk=lambda g,n=300:g.clock.run_for(n);vis=lambda g,s:g.is_visible(s);T=lambda g,s:g.inner_text(s)
    async def view(g,v): await g.evaluate(f"__go('{v}')");await tk(g)
    async def quiet(g):
      await g.evaluate("document.querySelector('#askNo')?.click()");await tk(g);await g.evaluate("document.querySelector('#cashNo')?.click()");await tk(g)
    store=lambda g:I(g,"JSON.parse(JSON.stringify(store.get()))")

    # three tabs, and every room by a tap
    g=await dev("2027-01-07T08:00:00",old());ok("three tabs",await g.locator("#nav button").all_inner_texts()==["Today","House","More"]);ok("opens on Today, whatever was open last, and asks nothing",await I(g,"vw")=="may" and await vis(g,"#today") and not await vis(g,"#ask"))
    await g.click("#n-nha");await tk(g);ok("House opens the rooms",await I(g,"vw")=="inside")
    for v,h in [("bep","KITCHEN"),("tra","TEA ROOM"),("thu","STUDY"),("ngu","BEDROOM"),("soan","DRESSING ROOM"),("sanh","HALL")]:
      await g.click(f"#rv .rm[data-go={v}]");await tk(g);ok("room: "+v,(await T(g,"#rmH h1")).upper()==h and await g.locator("#rv svg").count()==1);await g.click("#rv .pill");await tk(g)
    await g.click("#rv .rm[data-go=may]");await tk(g);ok("The control room is the same place by its door and by its tab",await I(g,"vw")=="may" and await g.get_attribute("#n-may","aria-current")=="page" and await vis(g,"#mon"))
    await g.evaluate("__back()");await tk(g);ok("Back goes one view back",await I(g,"vw")=="inside");await view(g,"bep");await g.click("#n-nha");await tk(g);ok("House goes to the rooms from anywhere",await I(g,"vw")=="inside");await view(g,"front");await g.click("#in");await tk(g);ok("and the front door does too",await I(g,"vw")=="inside")
    for v in await I(g,"Object.keys(VIEWS)"): await view(g,v);ok("no sideways scroll: "+v,await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0) if await g.evaluate("document.documentElement.scrollWidth-innerWidth") else None
    small=await I(g,"(()=>{const o=[];for(const v in VIEWS){go(v);render();for(const b of document.querySelectorAll('main button,#nav button,#rv button')){const r=b.getBoundingClientRect();if(r.width&&(r.height<32||r.width<32))o.push(v+':'+(b.id||b.textContent.slice(0,20)))}}return o})()");ok(f"nothing too small to tap: {small[:5]}",not small)
    noname=await I(g,"(()=>{const o=[];for(const v in VIEWS){go(v);render();for(const b of document.querySelectorAll('button,input,select,textarea'))if(b.offsetParent&&!(b.textContent.trim()||b.getAttribute('aria-label')||b.placeholder||b.labels?.length||b.querySelector('[aria-label]')))o.push(v+':'+(b.id||b.outerHTML.slice(0,60)))}return o})()");ok(f"every control has a name: {noname[:4]}",not noname)

    # moving in: nothing is lost, and doing it twice changes nothing
    s=await store(g);ok("old records are as they were",all(s.get(k)==v for k,v in old().items() if not k.startswith("meta/ask")));ok("the pantry is read once",s["pan/p1"]["n"]=="eggs")
    g2=await dev("2027-01-07T09:00:00",s);s2=await store(g2);ok("a second opening adds nothing",{k for k in s2 if k!="~m"}=={k for k in s if k!="~m"} and await I(g2,"S.home.size")==2)
    # the water goal of a day stays that day's
    n=await I(g2,"steps()");await view(g2,"than");await quiet(g2);await g2.fill("#waG","10");await g2.press("#waG","Tab");await tk(g2);ok("raising the goal rewrites no past day",await I(g2,"steps()")==n and await I(g2,"aimOf('2026-12-31')")==8 and await I(g2,"aimOf(key())")==10)
    for a in [1,8,10,20]:
      await I(g2,f"setS({{glasses:{a}}})");c=await I(g2,"(()=>{const s=document.querySelector('#cups svg');return [s.getAttribute('aria-label'),(s.innerHTML.match(/#3f98a8/g)||[]).length]})()");ok(f"tray for {a}: {c[1]} full cups",c[1]==a)
    await I(g2,"setS({glasses:3})")
    for i in range(5): await g2.click("#waGo");await tk(g2,100)
    c=await I(g2,"document.querySelector('#cups svg').innerHTML.match(/#3f98a8/g)");ok("past the goal: the true count, no extra cups: "+await T(g2,"#waN"),c is None and "5 of 3" in await T(g2,"#waN"));await g2.click("#waUn");await tk(g2);ok("undo takes one back",await I(g2,"glasses()")==4)

    # the incubator
    await view(g2,"uom");ok("ready",await T(g2,"#pomGo")=="Start focus" and await I(g2,"S.pom.at")==0);await g2.click("#lenC [data-v='10']");await tk(g2);await g2.click("#sds [data-k=gio]");await tk(g2);await g2.click("#pomGo");await tk(g2,60000);await g2.click("#sds [data-k=lai]");await tk(g2);ok("choosing the next seed leaves this one alone",await I(g2,"S.pom.s")=="gio" and await I(g2,"seedNow()")=="lai" and await T(g2,"#pomGo")=="Stop")
    await g2.click("#pomGo");await tk(g2);ok("stopped early: it rests, nothing is lost",await T(g2,"#pomGo")=="Resume seedling" and "stopped" in await T(g2,"#pomS") and await I(g2,"S.pom.r")=="gio" and await I(g2,"HS.sess().length")==3)
    await g2.click("#pomGo");await tk(g2,5000);ok("planted again as the same kind",await I(g2,"S.pom.s")=="gio")
    s=await store(g2);g3=await dev("2027-01-07T09:20:00",s);await tk(g3,1500);l=await I(g3,"HS.sess().map(s=>[s.id,s.k,s.x.e])");ok(f"finished while the app was closed, once: {l[0]}",len(l)==4 and l[0][1]=="gio" and l[0][2]==10);await I(g3,"credit(S.pom,Date.now()),credit({...S.pom},Date.now()+9e5)");await g3.reload();await tk(g3,1500);ok("and only once, however often it's asked",await I(g3,"HS.sess().length")==4)
    a,z=json.dumps(s),json.dumps(await store(g3));ok("two devices, one blossom",await I(g3,f"Object.entries(merge2({a},{z})).filter(([k])=>k=='days/2027-01-07').flatMap(([,v])=>Object.keys(v.i)).filter(x=>x.startsWith('pom')).length")==1)
    await g3.evaluate("(()=>{__s.taken=JSON.stringify([{k:'pom',f:25,b:5,at:Date.now()-40*6e4}]);__resume()})()");await tk(g3,900);ok("the widget's session gets the chosen seed",await I(g3,"HS.sess().filter(s=>s.k=='mai'&&s.x.e==25).length")==1)
    # what a session was for
    await I(g3,"putT({...make(parse('Read one paper 25m today #research')),id:'t9'})");await view(g3,"uom");await g3.select_option("#pomFor","t9");await g3.click("#pomGo") if await T(g3,"#pomGo")!="Start focus" else None;await tk(g3)
    if await T(g3,"#pomGo")!="Stop": await g3.click("#pomGo");await tk(g3)
    ok("knows what it's for",await I(g3,"S.pom.w")=="Read one paper");await tk(g3,60000*12);ok("and the grove keeps it",await I(g3,"HS.sess()[0].x.w")=="Read one paper")
    # the grove
    await view(g3,"vuon");t=await T(g3,"#groveS");ok("the year's trees","2027" in t and "Read one paper" in t);await g3.click("#vwC [data-y='2026']");await tk(g3);t=await T(g3,"#vwL");ok("sessions from before: one plain kind, real dates, nothing made up","FIRST TREE" in t.upper() and "3 sessions" in t and t.count("No task recorded")==3 and "30 December, 25 min" in t)
    ok("a session over New Year counts where it ended",await I(g3,"(()=>{log('pomX',{t:'Focus',p:1,e:25,at:+new Date(2027,0,1,0,10),s:'mai'},'2027-01-01');return HS.sess().find(s=>s.id=='pomX').y})()")==2027)
    r=await I(g3,"(()=>{const f=n=>+ART.grown(n).toFixed(3);return[f(1),f(5),f(12),f(40)]})()");ok(f"grows, then stops at twelve {r}",r[0]<r[1]<r[2]==r[3]==1)

    # keepsakes
    g=await dev("2027-01-07T10:00:00",old());await quiet(g);await view(g,"tra");n0=await I(g,"S.tx.size+S.spend.size")
    await g.click("#ksL ~ * [data-s=new], #ksF [data-s=new]");await g.fill("#ksN [data-f=n]","A café by the canal");await g.fill("#ksN [data-f=t]","Quiet upstairs.");await g.click("#ksN .btn");await tk(g);await g.click("#ksF [data-s=new]");await g.fill("#ksN [data-f=n]","a café by the canal");await g.fill("#ksN [data-f=d]","2027-01-02");await g.click("#ksN .btn");await tk(g)
    ok("a return adds a memory, not a second keepsake",await I(g,"[S.ks.size,S.me.size]")==[1,2] and "2 memories" in await T(g,"#ksO"));await g.click("#ksF [data-s=new]");await g.fill("#ksN [data-f=n]","A walk by the river");await g.select_option("#ksN [data-f=a]","leaf");await g.click("#ksN .btn");await tk(g);ok("a free walk is worth one too, and nothing is spent",await I(g,"S.ks.size")==2 and await I(g,"S.tx.size+S.spend.size")==n0);await g.click("#undo");await tk(g);ok("undo",await I(g,"[S.ks.size,S.me.size]")==[1,2])

    # belongings
    await view(g,"thu");await g.fill("#ownA","The Waves, Virginia Woolf\nA field guide\nEssays by a friend");await g.click("#ownG button");await tk(g);ok("books come in a list, with their authors",await I(g,"[...S.own.values()].map(x=>x.by||'')")==["Virginia Woolf","","a friend"])
    await g.locator("#ownL .own").first.click();await tk(g);await g.fill("#ownL [data-f=loc]","Bedside");await g.select_option("#ownL [data-f=st]","1");await g.click("#ownL [data-o=col][data-v='#14594f']");await tk(g);ok("choosing a colour keeps what was typed",await g.input_value("#ownL [data-f=loc]")=="Bedside");await g.locator("#ownL form .btn").first.click();await tk(g);ok("saved",await I(g,"(()=>{const x=[...S.own.values()][0];return x.loc=='Bedside'&&x.st===1&&x.col=='#14594f'})()") and "Reading" in await T(g,"#ownL"))
    ok("no photographs anywhere",await g.locator("input[type=file]").count()==0);await view(g,"soan");ok("clothes live in the bedroom only","Clothes" not in await T(g,"#ownT"))
    # something in the way, in one room, weighed with the rest
    await view(g,"thu");await g.fill("#impN","Papers pile up on the desk");await g.click("#impF button");await tk(g);ok("kept under its room","Papers pile up" in await T(g,"#impB") and await I(g,"[...S.prob.values()][0].rm")=="thu");await view(g,"ngu");ok("and not under another","Papers" not in await T(g,"#impB"));await view(g,"sanh");ok("but in Sảnh with all the others","Papers pile up" in await T(g,"#probL"))

    # the pantry and the shopping list
    await view(g,"bep");await g.fill("#shopBox","tofu 300g 15k, dish soap");await g.click("#shopAdd button");await tk(g);b1=g.locator("#shopL li:has-text('tofu') .ck");await b1.click();await tk(g);p=await I(g,"pantry().filter(x=>x.id[0]=='s').map(x=>[x.n,x.q,x.u])");e=await I(g,"spent2(weekOf(key())).l.length");ok(f"bought food goes into the pantry once, and is spent once: {p}",len(p)==1 and "tofu" in p[0][0] and e==1)
    ok("soap isn't shown among the groceries",await g.locator("#shopL li:has-text('dish soap')").count()==0 and await vis(g,"#shopOther"));await view(g,"sanh");await g.locator("#shopL li:has-text('dish soap') .ck").click();await tk(g);ok("soap doesn't",await I(g,"pantry().length")==2);await view(g,"bep");await g.locator("#shopDone li:has-text('tofu') .ck").click();await tk(g);ok("untick, and it comes out of both",await I(g,"pantry().length")==1 and await I(g,"spent2(weekOf(key())).l.length")==0)
    await g.locator("#panL [data-pd]").first.click();await tk(g);await g.locator("#panL form input").fill("eggs 2");await g.keyboard.press("Enter");await tk(g);ok("an amount can be corrected",await I(g,"pantry()[0].q")=="2" and await I(g,"pantry()[0].x")=="2027-01-20")
    a=await store(g);x=json.loads(json.dumps(a));y=json.loads(json.dumps(a));now=ms("2027-01-07",12);x["pan/p1"]={**x["pan/p1"],"q":"1"};x["~m"]["pan/p1"]=now;y["pan/q9"]={"id":"q9","n":"rice","q":"1","u":"kg","x":"","at":now};y["~m"]["pan/q9"]=now;m=await I(g,f"merge2({json.dumps(x)},{json.dumps(y)})");ok("edits on two devices both survive",m["pan/p1"]["q"]=="1" and m["pan/q9"]["n"]=="rice")
    await I(g,"(()=>{putM('meal',{...meal(),d:['trunghap'].filter(dishOf).length?['trunghap']:[DISH[0][0],DISH[1][0]],day:key()});render()})()");await g.click("#mealBuy");await tk(g);i0=await I(g,"(()=>{const i=[...S.shop.values()].find(i=>i.meal&&!i.got);return i&&i.id})()")
    if i0: await I(g,f"(()=>{{const i=S.shop.get('{i0}');putI({{...i,n:'Mine now',mine:1}});render()}})()");await g.click("#mealBuy");await tk(g);ok("planning again keeps what was changed by hand",await I(g,f"S.shop.get('{i0}')?.n")=="Mine now")
    ok("typed things stay too",await I(g,"[...S.shop.values()].some(i=>i.n=='dish soap')"))

    # four monitors
    await view(g,"may");t=await T(g,"#mon");ok("not recorded is said, not nought: "+t.replace("\n"," ")[:90],"not recorded" in t.lower() and "%" not in t and "score" not in t.lower());await g.click("#mon [data-go=than]");await tk(g);await g.fill("#domT","Slept 7 hours");await g.click("#domA button");await tk(g);await view(g,"may");ok("and then it's there","Slept 7 hours" in await T(g,"#mon"))
    await view(g,"tam");await g.fill("#domT","An hour by the river");await g.click("#domA button");await tk(g);await g.click("#domG [data-w='+']");await g.fill("#dgF [data-f=t]","river");await g.click("#dgF .btn");await tk(g);ok("an intention, without a verdict","1 of about 2 this week" in await T(g,"#domG"))
    await I(g,"(()=>{log('q1',{t:'Read one paper',g:'research',e:30,at:nw()},key());render()})()");await view(g,"tri");await g.select_option("#domR [data-mv=q1]","1");await tk(g);ok("a wrong side can be put right, and counts once",await I(g,"HS.monOf(S.days.get(key()).q1)")==1 and "Read one paper" not in await T(g,"#domR"))

    # Sunday tapes
    g=await dev("2027-01-03T17:50:00",old());await quiet(g);await view(g,"may");ok("before Sunday evening","Next one: today" in await T(g,"#tapS") and await I(g,"HS.weeks().length")==0);await tk(g,15*60000);ok("made at six",await I(g,"HS.weeks().length")==1)
    s=await store(g);g=await dev("2027-01-10T19:00:00",s);await quiet(g);await view(g,"bang");ok("a week missed is there at the next opening, none twice",await I(g,"HS.weeks()")==["2027-01-04","2026-12-28"]);await g.click("#tpB [data-tp='2026-12-28']");await tk(g);t=await T(g,"#tapeS");ok("side A has the facts","3 sessions, 1 h 15 min" in t and "2 of 7 days recorded" in t and "28 December 2026 to 3 January 2027".upper() in t.upper() and "Not recorded" in t)
    await g.fill("#tpW","A slow week, and a good one.");await g.locator("#tpF .btn").first.click();await tk(g);await I(g,"(()=>{log('late',{t:'Write to a friend',e:10,at:+new Date(2027,0,3,20,0)},'2027-01-03');render()})()");t=await T(g,"#tpB");ok("a late entry changes side A and leaves side B",("2 things" in t) and await g.input_value("#tpW")=="A slow week, and a good one.")
    await g.click("[data-ty=ex]");await tk(g);await g.uncheck("[data-tx=money]");await tk(g);await g.click("[data-ty=ex]");await tk(g);ok("what's left out stays out","Money" not in await T(g,"#tpB .gl"));await g.click("[data-ty=out]");await tk(g);c=await g.evaluate("__s.clip");ok("export","Side A" in c and "A slow week" in c and "Money" not in c)
    await g.click("#tpH [data-tp]");await tk(g);await g.fill("#tpQ","slow week");await tk(g);ok("found by her own words",await g.locator("#tpB .tpl").count()==1);await g.fill("#tpQ","");await tk(g)
    await g.click("#tpB [data-tp='2027-01-04']");await tk(g);await g.click("[data-ty=del]");await tk(g);ok("asks before it goes",await I(g,"HS.weeks().length")==2);await g.click("[data-ty=del]");await tk(g);ok("deleted",await I(g,"HS.weeks().length")==1);await g.click("#undo");await tk(g);ok("undo",await I(g,"HS.weeks().length")==2)

    # English on every surface, whatever the data; older dish names are read as the new ones
    o=old();o["days/2026-12-29"]={"d":"2026-12-29","i":{"k1":{"t":"Cook Trứng hấp","g":"home","e":20,"at":ms("2026-12-29",18)}}};g=await dev("2027-01-07T09:00:00",o);await quiet(g)
    VN=re.compile(r"[ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]",re.I);bad=[]
    for v in await I(g,"Object.keys(VIEWS)"):
      await view(g,v);await g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");await tk(g);x=await g.evaluate("(()=>{const o=[document.body.innerText.toLowerCase()];for(const e of document.querySelectorAll('[aria-label],[placeholder],svg text,option'))o.push(e.getAttribute('aria-label')||'',e.getAttribute('placeholder')||'',e.textContent);return o.join('\\n')})()")
      bad+=[(v,l.strip()[:90]) for l in x.split("\n") if VN.search(l)]
    print("  ",sorted({b[1] for b in bad})[:60]);ok("no Vietnamese but the app's name and real places",not [b for b in bad if not re.search("nhịp ngày|works? without|both work|như ý|diệu hà|street|park|theatre|stage|gallery|museum|nguyễn|gò vấp|book|, q|trương|trần|đường|wharf|house",b[1],re.I)])
    ok("an old dish is the new one, and its record untouched",await I(g,"S.days.get('2026-12-29').k1.t")=="Cook Soft steamed egg" and (await store(g))["days/2026-12-29"]["i"]["k1"]["t"]=="Cook Trứng hấp")

    # a bad week costs nothing, and Start again asks and can be undone
    h=await I(g,"[...S.home.keys()].join()");g=await dev("2027-03-20T09:00:00",await store(g));ok("ten weeks away, the house and grove are whole",await I(g,"[...S.home.keys()].join()")==h and await I(g,"HS.sess().length")==3)
    await quiet(g);await view(g,"khac");await g.click("#dSync > summary");await g.click("#dWipe summary");await g.click("#wipe");await tk(g);ok("the first tap only copies a backup",await I(g,"S.home.size")==2 and '"nhip":1' in await g.evaluate("__s.clip"));await g.click("#wipe");await tk(g);ok("the second empties it",await I(g,"S.home.size")==0);await g.click("#undo");await tk(g);ok("and undo brings it all back",await I(g,"S.home.size")==2 and await I(g,"HS.sess().length")==3)
    # three places in the study; rest; makeovers
    o=old();o.update({"tasks/w":{"id":"w","title":"Mark the essays","tag":"work","due":"2027-01-07","at":1},"tasks/q":{"id":"q","title":"Read one paper","tag":"research","due":None,"at":2},"tasks/l":{"id":"l","title":"French reading","tag":"learning","due":"2027-01-02","at":3},"tasks/m":{"id":"m","title":"Pay the rent","due":"2027-01-07","at":4},"own/c1":{"c":"cloth","n":"White shirt","col":0,"at":1},"own/c2":{"c":"cloth","n":"Navy trousers","col":0,"at":1},"own/c3":{"c":"cloth","n":"Green dress","st":1,"col":0,"at":1}})
    g=await dev("2027-01-07T09:00:00",o);await quiet(g);await view(g,"thu");L=lambda k:T(g,"#th-"+k)
    ok("each on its own surface","Mark the essays" in await L("desk") and "Read one paper" in await L("table") and "French reading" in await L("chair") and "Pay the rent" not in await T(g,"#thS"))
    ok("the armchair never says late","ago" not in (await L("chair")).lower() and "late" not in (await L("chair")).lower() and "Left" not in await L("chair"))
    ok("an old armchair thing isn't handed back in the morning",not await I(g,"recs({e:1,m:3,g:[4],mo:'',eo:'',go:''}).some(x=>x.id=='l')"))
    await g.select_option("[data-thm=q]","chair");await tk(g);ok("moved with a tap","Read one paper" in await L("chair") and "Read one paper" not in await L("table"));await g.click("#undo");await tk(g);ok("move undone","Read one paper" in await L("table"))
    await g.fill("[data-tha=table] input","Sketch the argument 45m");await g.press("[data-tha=table] input","Enter");await tk(g);ok("added where it was typed","Sketch the argument" in await L("table") and await I(g,"[...S.tasks.values()].find(t=>t.title=='Sketch the argument').mins")==45)
    await g.click("[data-th=go][data-id=q]");await tk(g);ok("focus begins from the room",await I(g,"S.pom.sp")=="table" and "Read one paper" in await T(g,"#thP"));await tk(g,26*60000);await tk(g);x=await I(g,"Object.values(S.days.get(key())).find(x=>x&&x.p)");ok("the blossom knows its place",x and x["sp"]=="table" and x["w"]=="Read one paper")
    await I(g,"setPom({...lens(),at:0})");await view(g,"thu");await g.click("[data-th=here][data-k=chair]");await tk(g,60*60000);await tk(g);ok("a place needs no task",await I(g,"Object.values(S.days.get(key())).filter(x=>x&&x.p&&x.sp=='chair'&&!x.w).length")==1)
    await view(g,"tri");t=await T(g,"#domF");ok("told apart in Mind: "+t.replace("\n"," "),"research table" in t and "armchair" in t)
    ok("work is offered by day",await I(g,"ideas(1).length")>0);s=await store(g);g=await dev("2027-01-07T18:30:00",s);await quiet(g);await view(g,"thu");t=await L("desk");ok("the desk closes at six","over for today" in t and "Mark the essays" not in t);ok("nothing from work is suggested",await I(g,"ideas(1).length")==0 and await I(g,"suggest(plan()).id")!="w")
    await view(g,"may");ok("her own list still shows it","Mark the essays" in await T(g,"main"));await view(g,"thu");await g.fill("[data-we]","20:00");await g.dispatch_event("[data-we]","change");await g.evaluate("document.activeElement.blur()");await tk(g,500);ok("her hour, not mine","Mark the essays" in await L("desk"))
    await view(g,"ngu");await g.click("#slB [data-routine=wind] > summary");await g.click("#slB [data-l=add] >> nth=0");await tk(g);await g.fill("[data-la=wind] input","Close the shutters");await g.press("[data-la=wind] input","Enter");await tk(g);await g.click("#slB [data-l=tick] >> nth=1");await tk(g);ok("a wind-down of her own","Close the shutters" in await T(g,"#slB") and await g.get_attribute("#slB [data-l=tick] >> nth=1","aria-pressed")=="true")
    await g.click("#dRestIdeas > summary");await g.click("[data-r='2']");await tk(g);a=await I(g,"document.querySelector('#slB .crd h2').textContent");await g.click("[data-r=no]");await tk(g);c=await I(g,"document.querySelector('#slB .crd h2').textContent");await g.click("[data-r=yes]");await tk(g);ok("rest by day goes on the list",a!=c and await I(g,f"[...S.tasks.values()].some(t=>t.title=={json.dumps(c)})"))
    await view(g,"soan");await g.click("[data-m=type][data-k=event]");await tk(g);await g.click("[data-m=begin]");await tk(g);ok("a day first",await I(g,"S.mk.size")==0);await g.fill("#mkD","2027-02-05");await g.click("[data-m=begin]");await tk(g);t=await T(g,"#mkG");ok("steps lead up to the day: "+t.replace("\n"," ")[:90],"By " in t)
    await g.click("[data-m=tick] >> nth=0");await tk(g);await g.click("[data-m=today] >> nth=0");await tk(g);ok("a step on today's list",await I(g,"[...S.tasks.values()].some(t=>t.title.startsWith('Take it to the tailor'))"));await g.click("[data-m=rest]");await tk(g);await g.click("[data-m=back]");await tk(g);ok("put down and picked up, ticks kept",await I(g,"[...S.mk.values()][0].s[0].on")==True)
    for i in range(1,6): await g.click(f"[data-m=tick] >> nth={i}");await tk(g)
    await g.click("[data-m=done]");await tk(g);ok("done, and kept","What changed (1)" in await T(g,"#mkO") or await g.locator("#dMk").count()==1)
    t=await T(g,"#mkW");ok("an outfit from what's owned, never what needs mending","White shirt" in t and "Navy trousers" in t and "1 to mend: Green dress" in t);await g.click("[data-m=wear]");await tk(g);ok("worn today",await I(g,"S.own.get('c1').wn")=="2027-01-07")
    await g.click("[data-m=new]");await tk(g);await g.fill("#mkF [data-f=t]","Shorter hair");await g.fill("#mkF [data-f=s]","Save three pictures\nBook the trim");await g.click("#mkF .btn");await tk(g);ok("one of her own",await I(g,"[...S.mk.values()].find(m=>m.k=='own').s.length")==2)
    await g.click("#mkL [data-routine] > summary >> nth=0");await g.click("#mkL [data-l=add] >> nth=0");await tk(g);await I(g,"0");s=await store(g);g=await dev("2027-01-08T07:00:00",s);await quiet(g);await view(g,"ngu");ok("by morning the ticks are gone, the list isn't",await g.locator("#slB .ck.on").count()==0 and "Close the shutters" in await T(g,"#slB"))
    t=await T(g,"#slB");await view(g,"soan");t+=await T(g,"#mkS");ok("nothing to chase",not re.search(r"streak|%|in a row|score|weight|calor|slim",t,re.I))

    # on the PC, the browser's own Back
    g=await dev("2027-01-07T09:00:00",old(),phone=False);await quiet(g);await view(g,"inside");await view(g,"thu");await g.go_back();await tk(g);ok("the browser's Back works too",await I(g,"vw")=="inside")
    await b.close()
asyncio.run(main())
