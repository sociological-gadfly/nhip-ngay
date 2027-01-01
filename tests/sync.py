# Two devices and a made-up GitHub: does everything arrive, and does nothing get lost?
import os,shutil,asyncio,json,datetime,re,base64,hashlib,threading,http.server,functools
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__));TOP=os.path.join(HERE,"..");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1).replace('"bell":false,"cal":false}','"bell":true,"cal":true}').replace('"All day thing"','"<i>All day</i>"')
NAT=NAT.replace("alive(){","hasKey:()=>!!st.key,setKey(r,k2){st.key=k2?{repo:r,key:k2}:null;k()},http(id,path,body){pyhttp(st.key?st.key.key:'',path,body).then(r=>__http(id,r[0],r[1]))},alive(){")
class Hub:
    def __init__(s): s.file=None;s.private=True;s.down=set();s.clash=0;s.puts=0
    def call(s,key,path,body,who):
        if who in s.down: return [0,""]
        if key!="github_pat_right_right_right": return [401,"{}"]
        if path=="": return [200,json.dumps({"private":s.private})]
        sha=lambda:hashlib.sha1(s.file.encode()).hexdigest()
        if not body: return [404,"{}"] if s.file is None else [200,json.dumps({"sha":sha(),"size":len(s.file),"content":"\n".join(re.findall(".{1,60}",base64.b64encode(s.file.encode()).decode()))})]
        b=json.loads(body)
        if s.clash: s.clash-=1;return [409,"{}"]
        if (s.file is None)!=("sha" not in b) or s.file is not None and b["sha"]!=sha(): return [409,"{}"]
        s.file=base64.b64decode(b["content"]).decode();s.puts+=1;return [200,"{}"]
async def main():
  hub=Hub();H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=TOP);H.log_message=lambda *a:None
  class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=TOP,**k)
    def log_message(s,*a): pass
  srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"]);t=datetime.datetime.fromisoformat("2026-12-30T08:50:00+07:00")
    async def dev(phone):
      c=await b.new_context(viewport={"width":412 if phone else 1200,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR","phone" if phone else "pc",e));g.on("console",lambda m:print("CON",m.text) if m.type=="error" and "404" not in m.text and "401" not in m.text and "409" not in m.text and "ERR_FAILED" not in m.text else None)
      await g.clock.install(time=t)
      if phone:
        await g.expose_function("pyhttp",lambda k,path,body:hub.call(k,path,body,"phone"));await g.add_init_script(NAT);await g.goto("file://"+os.path.join(TOP,"page","index.html"));await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}")
      else:
        async def route(r):
          if r.request.method=="OPTIONS": return await r.fulfill(status=204,headers={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"})
          s,x=hub.call(r.request.headers.get("authorization","")[7:],r.request.url.split("/repos/me/box")[1],r.request.post_data or "","pc")
          await (r.abort() if s==0 else r.fulfill(status=s,body=x,headers={"access-control-allow-origin":"*","content-type":"application/json"}))
        await c.route("https://api.github.com/**",route);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html");await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}")
      await g.clock.run_for(1200);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);return g
    async def wait(*gs):
      for _ in range(3):
        for g in gs: await g.clock.run_for(32000);await g.wait_for_timeout(150)
    async def connect(g,key="github_pat_right_right_right"):
      if not await g.locator("#dSync").evaluate("e=>e.open"): await g.click("#dSync > summary")
      if not await g.locator("#syncSet").evaluate("e=>e.open"): await g.click("#syncSet summary")
      await g.fill("#ghRepo","https://github.com/me/box");await g.fill("#ghKey",key);await g.click("#syncOn");await g.wait_for_timeout(300);await g.clock.run_for(500);return await g.inner_text("#syncSay")
    add=lambda g,l:g.fill("#box",l)
    async def put(g,*ls):
      for l in ls: await g.fill("#box",l);await g.press("#box","Enter")
    tasks=lambda g:g.evaluate("[...document.querySelectorAll('#today .tt b,#later .tt b')].map(e=>e.textContent).sort()")
    ph=await dev(True);pc=await dev(False)
    print("pc hides:",[await pc.locator(i).is_visible() for i in["#setup","#dTidy","#dPhone","#dUp"]])
    await put(ph,"Đọc sách 30m today #reading","Walk 20m every day 17:30","Call Lan tomorrow");await ph.fill("#shopBox","Gạo 180k, soap");await ph.click("#shopAdd button")
    print("wrong key:",await connect(ph,"github_pat_wrong_wrong_wrong"));hub.private=False;print("public:",await connect(ph));hub.private=True;print("phone:",await connect(ph));print("pc:",await connect(pc));await wait(ph,pc)
    a,c=await tasks(ph),await tasks(pc);print("same:",a==c,c);print("shop on pc:",await pc.inner_text("#shopSum"),"| cal:",await pc.inner_text("#calSay"))
    # both offline, both change
    hub.down={"phone","pc"};await ph.click("#today .ck >> nth=0");await put(pc,"From the PC 10m today");await pc.locator("#shopL .ck").first.click();await pc.locator("#today li:has-text('Walk') .ck").click();await ph.locator("#later .tt:has-text('Call Lan')").click();await ph.locator("[data-do=del]").click();await wait(ph,pc);print("offline:",await ph.inner_text("#syncSay"))
    hub.down=set();hub.clash=1;await wait(ph,pc);await wait(ph,pc);a,c=await tasks(ph),await tasks(pc);print("same:",a==c,a);print("finished:",await ph.inner_text("#doneN"),"/",await pc.inner_text("#doneN"),"| shop",await ph.inner_text("#shopSum"),"/",await pc.inner_text("#shopSum"))
    n=hub.puts;await wait(ph,pc);print("idle writes:",hub.puts-n)
    await pc.locator("#today li:has-text('From the PC') .tt").click();await pc.click("#today [data-do=start]");await wait(pc,ph);await ph.evaluate("document.querySelector('#dNext').open=true");print("timer on phone:",(await ph.inner_text("#now")).split("\n")[0:3:2])
    await pc.reload();await pc.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}");await pc.clock.run_for(1500);print("pc reload same:",await tasks(pc)==c,"| key in store:", "github_pat" in await pc.evaluate("localStorage.nhip"),"| key in file:","github_pat" in hub.file)
    await pc.click("#dSync > summary");await pc.click("#syncOff");print("off:",await pc.inner_text("#syncSay"),len(await tasks(pc)));await pc.evaluate("scrollTo(0,0)");await pc.screenshot(path="/tmp/pc.png");print("overflow",await pc.evaluate("document.documentElement.scrollWidth-innerWidth"))
    await b.close()
asyncio.run(main())
