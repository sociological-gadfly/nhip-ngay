# Find something now, against a stand-in for Google: which keys pass the test, what is shown, and where the key does not go.
import os,shutil,asyncio,json,datetime,threading,functools,http.server
from playwright.async_api import async_playwright
TOP=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a): pass
KEY="AIzaStandInKeyStandInKeyStandIn123456"
ROWS=["Café | Quán Lặng | 12 Hẻm Nhỏ, Quận 3 | any | 30k-50k | shade and few phones","Event | Tranh lụa | 97A Phó Đức Chính | 28/12-10/1 | free | silk paintings","Event | Đã qua | Ở đâu đó | 1/12-5/12 | free | over already","Café | <img src=x onerror=alert(1)> | A | any | not given | b"]
TEXT="Here you go:\n"+"\n".join(ROWS)
def answer(search=True):
  b=len(TEXT[:TEXT.index(ROWS[1])].encode());sup=[{"segment":{"startIndex":13,"endIndex":60,"text":ROWS[0]},"groundingChunkIndices":[0]},{"segment":{"startIndex":b,"endIndex":b+20},"groundingChunkIndices":[1,2]}]
  g={"webSearchQueries":["x"],"groundingChunks":[{"web":{"uri":"https://vertexaisearch.cloud.google.com/a","title":"quanlang.vn"}},{"web":{"uri":"https://vertexaisearch.cloud.google.com/b","title":"tranh.vn"}},{"web":{"uri":"javascript:alert(1)","title":"bad"}}],"groundingSupports":sup,"searchEntryPoint":{"renderedContent":"<style>.c{color:red;background:url(https://evil.example/x)}</style><div class='c'><img src=x onerror='window.hit=1'><script>window.hit=1</script><a class='c' href='https://www.google.com/search?q=quan' onclick='window.hit=1'>quán cà phê</a><a href='javascript:window.hit=1'>no</a></div>"}} if search else {}
  return {"candidates":[{"content":{"parts":[{"text":TEXT}]},"groundingMetadata":g}]}
def err(s,m): return s,{"error":{"code":s,"message":m}}
async def main():
  ok=lambda n,c:print("ok " if c else "BAD",n);srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=TOP));threading.Thread(target=srv.serve_forever,daemon=True).start()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    async def dev(google):
      c=await b.new_context(viewport={"width":1000,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e));g.calls=[];await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-30T15:10:00+07:00"))
      async def route(r):
        h={"access-control-allow-origin":"*","access-control-allow-headers":"*","access-control-allow-methods":"*"}
        if r.request.method=="OPTIONS": return await r.fulfill(status=204,headers=h)
        m=r.request.url.split("/models/")[1].split(":")[0];body=json.loads(r.request.post_data);g.calls.append((m,"tools" in body,r.request.url,r.request.headers.get("x-goog-api-key"),body["contents"][0]["parts"][0]["text"]));s,x=google(m,"tools" in body);await r.fulfill(status=s,body=json.dumps(x),headers={**h,"content-type":"application/json"})
      await c.route("https://generativelanguage.googleapis.com/**",route);await g.goto(f"http://127.0.0.1:{srv.server_port}/index.html");await g.clock.run_for(1200);await g.evaluate("document.querySelector('#askNo')?.click()");await g.clock.run_for(300);await g.evaluate("document.querySelector('#cashNo')?.click()");await g.clock.run_for(300);await g.click("#n-shop");await g.click("#r-out");return g
    async def test(g,k=KEY):
      await g.fill("#liveKey",k);await g.click("#liveK button");await g.wait_for_timeout(700);return await g.inner_text("#live .ltest") if await g.locator("#live .ltest").count() else await g.inner_text("#tmsg")
    g=await dev(lambda m,s:(200,answer()));t=await test(g,"short");ok("odd key: "+t,"look like a key" in t and not g.calls)
    t=await test(g);ok("free search works: "+t.split("\n")[0],"Search works, with gemini-2.5-flash-lite" in t and len(g.calls)==1);ok("key in the header only",g.calls[0][3]==KEY and KEY not in g.calls[0][2]+g.calls[0][4])
    # only newer models may search
    h=await dev(lambda m,s:(200,answer()) if m=="gemini-3.5-flash-lite" else err(404,"This model is no longer available to new users."));t=await test(h);ok("falls through to a newer model","with gemini-3.5-flash-lite" in t and [c[0] for c in h.calls]==["gemini-2.5-flash-lite","gemini-2.5-flash","gemini-3.5-flash-lite"])
    # the catch
    h=await dev(lambda m,s:err(429,f"Quota exceeded, limit: 0 for key {KEY}") if s else (200,{"candidates":[{"content":{"parts":[{"text":"yes"}]}}]}));t=await test(h);ok("the catch is named: "+t.split("\n")[0],"isn't allowed to search" in t and "limit: 0" in t and len(h.calls)==5);ok("an error never shows the key",KEY not in t and "[key]" in t);ok("a key that failed isn't kept",await h.evaluate("localStorage.getItem('nhip-gem')")==None)
    h=await dev(lambda m,s:err(400,"API key not valid. Please pass a valid API key."));t=await test(h);ok("wrong key, one call","doesn't recognise" in t and len(h.calls)==1)
    h=await dev(lambda m,s:(200,answer(False)));t=await test(h);ok("an answer without a search doesn't count","Search works" not in t and "didn't search" in t)
    # use it
    await g.click("#lk-free");await g.fill("#liveA","Quận 3");await g.fill("#liveW","quiet");await g.click("#liveGo");await g.wait_for_timeout(500);c=g.calls[-1][4];ok("asks for what was chosen","free cultural events" in c and "Quận 3" in c and "quiet" in c and "2026-12-30" in c);ok("words stay in the box",await g.input_value("#liveW")=="quiet")
    t=await g.inner_text("#liveL");ok("three shown, the finished one not",await g.locator("#liveL li").count()==3 and "Đã qua" not in t);ok("sources beside each",await g.locator("#liveL li:has-text('Quán Lặng') a").inner_text()=="quanlang.vn" and await g.locator("#liveL li:has-text('Tranh lụa') a").count()==1 and "No source given" in t)
    r=await g.evaluate("(()=>{const r=document.querySelector('#liveS').shadowRoot;return [r.querySelectorAll('a').length,r.querySelector('a').href,r.querySelectorAll('a')[1].hasAttribute('href'),r.querySelectorAll('img,script').length,/url/.test(r.querySelector('style').textContent),!!window.hit,document.querySelectorAll('#liveL img').length]})()");ok(f"Google's suggestions shown, nothing runs {r}",r==[2,"https://www.google.com/search?q=quan",False,0,False,False,0])
    await g.locator("#liveL li:has-text('Tranh lụa') [data-i]").click();s=await g.evaluate("localStorage.getItem('nhip')");ok("planned","Go to Tranh lụa, 97A Phó Đức Chính" in s and '"due":"2027-01-02"' in s);ok("nothing else is stored","quanlang" not in s and "Quán Lặng" not in s);ok("the key isn't in the lists",KEY not in s and KEY not in await g.content())
    await g.screenshot(path="/tmp/live.png",full_page=True)
    for i in range(19): 
      if await g.is_enabled("#liveGo"): await g.click("#liveGo");await g.wait_for_timeout(120)
    n=len(g.calls);ok(f"stops at twenty: {n}",n==20 and not await g.is_enabled("#liveGo"));await g.click("#liveX");ok("the key can be forgotten",await g.evaluate("localStorage.getItem('nhip-gem')")==None and await g.is_visible("#liveKey"))
    await b.close()
asyncio.run(main())
