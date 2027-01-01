# Places of her own: Google Maps links read and drawn, short links opened by the phone (a stand-in here), and the hand-off to another AI.
import os,tempfile,shutil,asyncio,json,datetime,re,threading,functools,http.server
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace("alive(){","pom(t){st.pom=t;k()},water(t){st.water=t;k()},apps(){return JSON.stringify([{p:'v',n:'Video',on:true},{p:'m',n:'Mail',on:false}])},block(p,o){st.block=p+o;k()},gate(v){st.gate=v;k()},askUse(){st.use=true;k();__perm()},askOver(){st.over=true;k();__perm()},info(){},share(t){st.shared=t;k()},alive(){").replace("cal:st.cal}","cal:st.cal,use:!!st.use,over:!!st.over,gate:st.gate!==false}")
# a copy of the page that lets the test look inside
NAT=NAT.replace("share(t){","shared(){const t=st.in||'';st.in='';k();return t},open(u){st.opened=u;k()},follow(i,u){(st.asked=st.asked||[]).push(u);k();const a=JSON.parse(window.__ans||'{}');setTimeout(()=>__follow(i,JSON.stringify(a[u]||{url:u,net:2})),50)},share(t){")
_s=open(PAGE,encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a): pass
KEY="AIzaStandInKeyStandInKeyStandIn123456"
async def main():
  I=lambda g,x:g.evaluate("x=>window.__t(x)",x);ok=lambda n,c:print("ok " if c else "BAD",n);T=lambda g,s:g.inner_text(s);vis=lambda g,s:g.is_visible(s)
  srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=os.path.dirname(PAGE)));threading.Thread(target=srv.serve_forever,daemon=True).start()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(when="2026-12-30T15:20:00",google=None,seed=None,w=412):
      c=await b.new_context(viewport={"width":w,"height":892},timezone_id="Asia/Ho_Chi_Minh",color_scheme="dark" if google else "light");g=await c.new_page();g.calls=[];g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat(when+"+07:00"))
      if google:
        async def route(r):
          h={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"}
          if r.request.method=="OPTIONS": return await r.fulfill(status=204,headers=h)
          body=json.loads(r.request.post_data);t=body["contents"][0]["parts"][0]["text"];g.calls.append((r.request.url,r.request.headers.get("x-goog-api-key"),t,"tools" in body));s,x=google(t);await r.fulfill(status=s,body=json.dumps(x if s!=200 else {"candidates":[{"content":{"parts":[{"text":x if isinstance(x,str) else json.dumps(x)}]}}]}),headers={**h,"content-type":"application/json"})
        await c.route("https://generativelanguage.googleapis.com/**",route);await g.add_init_script(UNFOLD);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
      else:
        if seed: await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})))
        await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE)
      await g.clock.run_for(1200);await g.evaluate("""document.querySelector('#dExt').open=true;{const c=document.querySelector('[data-x=ext]');c.checked||c.click()}""");await g.clock.run_for(300);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.evaluate("__go('shop')");await g.evaluate("__go('tra')");return g
    async def ask(g,q): await g.fill("#outI",q);await g.click("#outF button");await g.wait_for_timeout(300)
    async def shot(g,n): await g.clock.run_for(8000);await g.screenshot(path=f"/tmp/{n}.png",full_page=True)
    L="https://www.google.com/maps/place/Sample+Coffee+%26+Bakery+Lab/@10.8400062,106.6669154,17z/data=!3m1!4b1!4m6!3m5!1s0x1111111111111111:0x2222222222222222!8m2!3d10.8400062!4d106.6669154!16s%2Fg%2F0?hl=en&entry=ttu"
    S1="https://maps.app.goo.gl/AAAA1111";S2="https://maps.app.goo.gl/BBBB2222?g_st=ac"
    # reading links
    g=await dev(google=lambda t:(400,{}),w=1000);R=lambda s:I(g,"readPaste("+json.dumps(s)+").l")
    r=(await R(L))[0];ok("a full link: name, position, number",r["n"]=="Sample Coffee & Bakery Lab" and r["la"]==10.8400062 and r["ln"]==106.6669154 and r["fid"].startswith("0x11111111") and not r.get("ab"))
    r=(await R("https://www.google.com/maps/place/Qu%C3%A1n+L%E1%BA%B7ng,+12+H%E1%BA%BBm+Nh%E1%BB%8F,+Qu%E1%BA%ADn+3,+H%E1%BB%93+Ch%C3%AD+Minh/data=!4m2!3m1!1s0x1:0x2"))[0];ok(f"name and address without a position: {r['n']} / {r['a']}",r["n"]=="Quán Lặng" and "Quận 3" in r["a"] and "la" not in r)
    r=await R("Title,Note,URL,Tags,Comment\n,,,,\nThe Workshop,,https://www.google.com/maps/place/The+Workshop/data=!4m2!3m1!1s0x3:0x4,,\n\"Bún, chả\",hay,https://www.google.com/maps/place/B%C3%BAn/data=!4m2!3m1!1s0x5:0x6,,");ok(f"a list exported from Google: {[x['n'] for x in r]}",len(r)==2 and r[0]["g"].endswith("0x3:0x4"))
    r=await R("My picks\nQuán A\n"+S1+"\n- Quán B: "+S2+"\n"+S1+" "+S2);ok(f"names beside short links: {[x['n'] for x in r]}",[x["n"] for x in r]==["Quán A","Quán B","",""] and all(x["short"] for x in r))
    r=await R("Quán C\n9 Hẻm Sâu, Phường 5, Quận 10\n"+S1);ok("name, address, link",r[0]["n"]=="Quán C" and "Quận 10" in r[0]["a"])
    r=(await R("https://www.google.com/maps?q=10.7626,106.6602"))[0];ok("a bare position",r["la"]==10.7626 and not r["n"])
    for u,w in [("https://www.google.com/maps/dir/a/b/@10.7,106.6,14z","route"),("https://www.google.com/maps/@10.7,106.6,14z","view")]: ok(f"told apart: a {w}",w in await I(g,"readPaste("+json.dumps(u)+").bad"))
    for u in ["https://google.com.evil.com/maps/place/X/@10.7,106.6,1z","https://evil.com/maps","javascript:alert(1)","https://maps.app.goo.gl.evil.com/x"]: ok("not a Maps link: "+u[:34],not await R(u))
    a=await I(g,"['1/2 Lê Đức Thọ, Gò Vấp, Hồ Chí Minh 70000','12 Đường D2, Bình Thạnh','Phường 5, Quận 10, TP.HCM','Q.3','5 Đ. 3 Tháng 2, Quận 10','Thảo Điền, Thủ Đức','Đà Lạt','12 Phú Nhuận Street, District 1'].map(x=>areaIn(x)?.[0]||null)");ok(f"districts: {a}",a[:5]==["Gò Vấp","Bình Thạnh","Q10","Q3","Q10"] and a[6]==None and a[5]=="Q2" and a[7]=="Q1")
    # on the PC
    await g.click("#dMap summary");await g.fill("#area","Gò Vấp");await g.press("#area","Tab");await g.fill("#mpP","nothing here");await g.click("#mpGo");ok("odd text stopped","No Google Maps link" in await T(g,"#tmsg"))
    P=lambda n,a,b:f"https://www.google.com/maps/place/{n}/@{a},{b},17z/data=!3d{a}!4d{b}"
    many="\n".join([L,P("The+Workshop+Coffee",10.7736,106.7053),P("B%E1%BA%A3o+t%C3%A0ng",10.7698,106.6993),P("Quan+Ba",10.7741,106.7049),P("Thao+Dien+Books",10.8050,106.7330),P("Da+Lat+Station",11.9416,108.4530),"https://www.google.com/maps/place/Qu%C3%A1n+L%E1%BA%B7ng,+12+H%E1%BA%BBm+Nh%E1%BB%8F,+Qu%E1%BA%ADn+3/data=!4m2!3m1!1s0x1:0x2",S1])
    await g.fill("#mpP",many);await g.click("#mpGo");t=await T(g,"#mpL");ok("seven numbered, one waiting, one outside: "+await T(g,"#tmsg"),await g.locator("#mpM g").count()==6 and "Outside this map" in t and "Not placed yet" in t and "Somewhere in Q3" in t);ok("nearest home first",await g.locator("#mpL b").first.inner_text()=="Sample Coffee & Bakery Lab");ok("neighbours named: "+(await T(g,"#mpT"))[:90],"apart" in await T(g,"#mpT") and "Quan Ba" in await T(g,"#mpT"))
    n=await I(g,"S.out.size");await g.fill("#mpP",L);await g.click("#mpGo");ok("the same link twice is one place",await I(g,"S.out.size")==n);ok("kinds guessed",await I(g,"[...S.out.values()].filter(x=>x.k=='ca').length")==2)
    await g.locator("#mpL .mn").nth(1).click();await g.locator("#mpM .mt").nth(3).click();h=await g.get_attribute("#mpR a","href");ok("a route through two: "+h[-70:],h.startswith("https://www.google.com/maps/dir/?api=1&destination=") and "waypoints=" in h);await shot(g,"p1");await g.click("#mpW");await g.locator("#mpM").screenshot(path="/tmp/p4.png");await g.click("#mpW")
    d=await I(g,"kmOf(toXY(10.7736,106.7053),toXY(10.7741,106.7049))*1000");ok(f"distance about 71 m: {d:.0f}",60<d<80)
    await g.locator("#mpL [data-a=del]").first.click();ok("removed",await I(g,"S.out.size")==n-1);await g.click("#tundo") if await g.locator("#tundo").count() else await g.click("#toast button");ok("and back",await I(g,"S.out.size")==n)
    # planning with them
    await ask(g,"a quiet café near home, alone, saturday, 150k");await g.click("#outC [data-v=any]");await g.click("#outC [data-v=flex]");s=await I(g,"ow().s.map(s=>outs().find(x=>x.id==s.id)?.n||s.t)");ok(f"near home picks what is near: {s}",any("Sample" in x for x in s) and not any("Workshop" in x or "Thao" in x for x in s))
    # the hand-off
    await g.context.grant_permissions(["clipboard-read","clipboard-write"],origin=None);await g.evaluate("__go('khac')");await g.evaluate("for(const i of['dExt','dOutAI'])document.getElementById(i).open=true;{const c=document.querySelector('[data-x=ext]');c.checked||c.click()}");await g.clock.run_for(600);await g.click("#oH");q=await g.evaluate("navigator.clipboard.readText()");ok("the question goes along",all(x in q for x in["a quiet café near home","Just me","Saturday","around Gò Vấp","Sample Coffee","The Workshop Coffee","Street and district","multiple-choice"]) and "TikTok" not in q and "undefined" not in q);print("\n".join("   |"+x for x in q.splitlines()))
    await g.fill("#oP","Sure! Here you go:\nCafé | Nhà Bên | 5 Lê Sao, Gò Vấp | any | 30k-50k | fans, shade and few phones | https://example.com/a\nEvent | Phim cũ | 9 Quang Trung, Gò Vấp | 2/1-3/1 | free | old films | https://example.com/b");await g.click("#oB");await g.clock.run_for(600);await g.evaluate("__go('shop')");t=await T(g,"#outC");ok("its lines are in the plan","Nhà Bên" in t and "Phim cũ" in t and await g.input_value("#oP")=="");ok("and on the map",any("Nhà Bên" in x for x in await I(g,"myPlaces().map(x=>x.n)")));await shot(g,"p2")
    ok("no sideways scroll",await g.evaluate("document.documentElement.scrollWidth-innerWidth")==0);st=json.loads(await g.evaluate("localStorage.getItem('nhip')"))
    # on the phone, app 1.6: the waiting link is opened
    A={S1:{"url":L,"hit":"","title":""},S2:{"url":"https://www.google.com/maps/place/X/data=!4m2!3m1!1s0x9:0x9","hit":"10.7800,106.6900","title":"Hidden Garden Tea · 8 Alley, Quận 3"},"https://maps.app.goo.gl/CCCC":{"url":"https://www.google.com/maps/placelists/list/abc","hit":"","title":""}}
    g=await dev();await g.evaluate("a=>window.__ans=a",json.dumps(A));await g.evaluate("t=>{__s.in=t}","Quán gì đó\n"+S2);await g.evaluate("__resume()");await g.clock.run_for(500);x=(await I(g,"myPlaces()"))[0];ok(f"shared from Google Maps, opened and placed: {x['n']}, {x['a']}",x["la"]==10.78 and "Quận 3" in x["a"] and await vis(g,"#mpM svg"))
    await g.fill("#mpP",S1+"\nhttps://maps.app.goo.gl/CCCC\nhttps://maps.app.goo.gl/DDDD");await g.click("#mpGo");await g.clock.run_for(3000);t=await T(g,"#mpL");ok("a list and a dead link say so","whole list" in t and "couldn't find" in t);ok("the dead one was tried three times",sum("DDDD" in u for u in await g.evaluate("__s.asked"))==3);await shot(g,"p3")
    await g.locator("#mpL [data-web]").first.click();ok("opens in Maps",(await g.evaluate("__s.opened")).startswith("https://"));await g.evaluate("()=>{__s.in='Buy film for the camera'}");await g.evaluate("__resume()");ok("other text waits in the box",await g.input_value("#box")=="Buy film for the camera")
    # on the phone, app 1.5
    NATOLD=NAT.replace("shared(){","no1(){").replace("open(u){","no2(){").replace("follow(i,u){","no3(i,u){");c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-30T20:20:00+07:00"));await g.add_init_script(NATOLD);await g.goto("file://"+PAGE);await g.clock.run_for(1200);await g.evaluate("__go('shop')");await g.evaluate("__go('tra')");await g.click("#dMap summary");await g.fill("#mpP",L+"\n"+S1);await g.click("#mpGo");t=await T(g,"#mpL");ok("the older app still maps full links and says what it can't","needs app 1.6" in t and await g.locator("#mpM g").count()==1);await g.locator("#mpL [data-web]").first.click();ok("and shares links instead of opening them",(await g.evaluate("__s.shared")).startswith("https://"))
    await b.close()
asyncio.run(main())
