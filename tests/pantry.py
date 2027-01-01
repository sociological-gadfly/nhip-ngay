# Pantry from a messy paste, suggestions with reasons, three taps after cooking, labels.
import os,re,shutil,asyncio,tempfile,json
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
async def main():
  ok=lambda n,c:print("ok " if c else "BAD",n)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"]);c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e))
    await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.wait_for_timeout(1200)
    for q in ("#askNo","#cashNo"): await g.evaluate(f"document.querySelector('{q}')?.click()")
    J=lambda x:g.evaluate("x=>window.__t(x)",x)
    await g.evaluate("__go('shop')");await g.evaluate("__go('bep')")
    await g.fill("#panIn","🥚 eggs 6, tofu tomorrow\n- 1/2 onion\n300g pork mince by tomorrow; khoai tây 500g\nbơ lạt hsd 1/1/2020");await g.click("#panGo")
    l=await J("pantry().map(p=>[p.q,p.u,p.n,p.x?gap(p.x):null])");print(json.dumps(l,ensure_ascii=False));ok("messy paste",len(l)==6 and l[2]==["1/2","","onion",None] and l[1][3]==1 and l[3][3]==1 and l[3][2]=="pork mince" and l[5][3]<0)
    ok("expired isn't counted",await J("!('bolat' in panHave())"))
    t=await g.inner_text("#panR");ok("suggests with reasons","Why:" in t and "Missing:" in t and "uses" in t);print(t[:400].replace("\n"," | "))
    ok("pantry comes off the shopping list",await J("basket(['trunghap'],{...meal(),more:false}).l.every(x=>x.k!='trung')"))
    first=await J("picks()[0].d[0]");await g.click(f"#pk-{first}");await g.click(f"#panR #rt-0-{first}");ok("not again hides it",await J(f"picks().every(x=>x.d[0]!='{first}')&&mealPlan({{...meal(),mode:'goddess',b:2e6,n:14}}).indexOf('{first}')<0"))
    await g.locator("#panR summary").click();await g.click(f"[data-back={first}]");ok("brought back",await J(f"cooked().r['{first}']===undefined"))
    x=await J("[labels(dishOf('shak')),labels(dishOf('bolo')),labels(dishOf('canhbi'))]");print(x);ok("labels",("Vegetarian" in x[0]) and "Vegan" not in x[0] and "Pescatarian" not in x[1])
    await J("putD('w9',{id:'w9',n:'Garlic pasta',s:2,h:8,t:15,i:[['200','g','spaghetti'],['2','cloves','garlic']],m:['Boil.','Toss with oil.']})");await g.evaluate("window.__t('dGo')({at:'see',id:'w9'})")
    ok("own dish vegan",await g.get_attribute("#myD [data-lab='1']","aria-pressed")=="true");await g.click("#myD [data-lab='1']");ok("she can correct it",await J("!dLabs(S.dish.get('w9')).includes('Vegan')"));await g.click("#myD #rt-2-w9");ok("love recorded",await J("cooked().r.w9")==2)
    await g.evaluate("window.scrollTo(0,0)");await g.locator("#foodS").screenshot(path="/tmp/w/p.png",clip=None) if False else await g.screenshot(path="/tmp/w/p.png")
    await g.reload();await g.wait_for_timeout(1200);ok("kept after reload",await J("pantry().length==6&&cooked().r.w9==2"))
    await b.close()
asyncio.run(main())
