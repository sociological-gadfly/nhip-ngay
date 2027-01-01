# Her own dishes: a messy paste is sorted on the device, checked, kept, scaled and sent to shopping.
import os,re,shutil,asyncio,tempfile,json,datetime
from playwright.async_api import async_playwright
from unfold import UNFOLD
HERE=os.path.dirname(os.path.abspath(__file__));CHROME=shutil.which("google-chrome") or shutil.which("chromium")
NAT=re.search(r"NAT='''(.*?)'''",open(os.path.join(HERE,"basics.py")).read(),re.S).group(1)
_s=open(os.path.join(HERE,"..","page","index.html"),encoding="utf-8").read().replace("script-src 'unsafe-inline'","script-src 'unsafe-inline' 'unsafe-eval'");_i=_s.rindex("}\n</script>");PAGE=os.path.join(tempfile.mkdtemp(),"index.html");open(PAGE,"w",encoding="utf-8").write(_s[:_i]+";window.__t=x=>eval(x)\n"+_s[_i:])
A="""Thịt kho trứng 🍲
Nguyên liệu (cho 4 người):
- 500g thịt ba chỉ
- Trứng vịt: 6 quả
- 2 muỗng canh nước mắm, 1,5 muỗng đường
- hành tím, tỏi
Cách làm:
1. Ướp thịt với nước mắm và đường 30 phút.
2. Luộc trứng rồi bóc vỏ.
3. Kho lửa nhỏ 1 tiếng. #monngon"""
B="Easy fried rice! Ingredients: 2 cups cooked rice, 2 eggs, 1/2 onion, a pinch of salt. Method: Heat the oil. Fry the onion, then add the eggs and rice. #food"
C="""Garlic greens
300 g morning glory
4 cloves garlic
salt and pepper
Wash the greens well and drain them.
Fry the garlic until golden then add the greens."""
async def main():
  ok=lambda n,c:print("ok " if c else "BAD",n)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"]);c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e))
    await g.add_init_script(NAT+UNFOLD);await g.goto("file://"+PAGE);await g.wait_for_timeout(1200)
    for q in ("#askNo","#cashNo"): await g.evaluate(f"document.querySelector('{q}')?.click()")
    J=lambda x:g.evaluate("x=>window.__t(x)",x);P=lambda t:g.evaluate("t=>window.__t('parseDish')(t)",t)
    a=await P(A);print(json.dumps(a,ensure_ascii=False));ok("Vietnamese list",a["n"]=="Thịt kho trứng" and a["s"]==4 and len(a["i"])==6 and len(a["m"])==3 and a["i"][1]==["6","quả","Trứng vịt"])
    x=await P(B);print(json.dumps(x));ok("one run-on caption",len(x["i"])==4 and len(x["m"])==2)
    y=await P(C);print(json.dumps(y));ok("no headings",y["n"]=="Garlic greens" and len(y["i"])==3 and len(y["m"])==2)
    await g.evaluate("__go('shop')");await g.evaluate("__go('bep')");await g.click("[data-d2=new]");await g.fill("#dIn",A);await g.click("[data-d2=read]");await g.fill("#myD [data-f=n]","Thịt kho");await g.click("#myD [data-d2=toS][data-i='5']");await g.click("#myD [data-d2=toI][data-i='3']")
    await g.screenshot(path="/tmp/w/e.png",full_page=False);await g.locator("#myD").screenshot(path="/tmp/w/e.png")
    await g.click("[data-d2=save]");await g.click("[data-d2=more]");await g.click("[data-d2=more]");t=await g.inner_text("#myD");ok("servings scale","750 g thịt ba chỉ" in t)
    await g.click("[data-d2=buy]");ok("on the shopping list",await J("wants().length")==6);await g.click("[data-d2=back]");t=await g.inner_text("#myD");ok("suggested","This week you could cook Thịt kho" in t)
    await g.reload();await g.wait_for_timeout(1200);ok("kept after reload",await J("S.dish.size")==1)
    await g.evaluate("__go('shop')");await g.evaluate("__go('bep')");await g.click("#myD li [data-see]");await g.click("[data-d2=edit]");await g.fill("#myD [data-f=n]","Kho");await g.click("[data-d2=save]");ok("edited",await J("[...S.dish.values()][0].n")=="Kho")
    await g.click("[data-d2=del]");ok("deleted",await J("S.dish.size")==0);await g.click("#undo");ok("undone",await J("S.dish.size")==1)
    await J("putD('w1',{id:'w1',n:'Butter pasta',s:2,h:8,t:20,i:[['200','g','spaghetti'],['30','g','butter'],['2','cloves','garlic'],['1','tbsp','nutmeg'],['','','salt']],m:['Boil the pasta.','Toss with butter.']})")
    q=await J("[dishOf('w1')[6],dishOf('w1')[9],basket(['w1'],{...meal(),more:false}).l.map(x=>[x.n,x.p])]");print(json.dumps(q,ensure_ascii=False));ok("priced from the list, unknown names unpriced",q[0]=={"my":200,"bolat":30,"toi":1} and q[1]==["nutmeg"])
    await J("putMeal({mode:'lazy',b:2000000,d:['w1'],day:key()})");await g.click("#mealL [data-d=w1]");t=await g.inner_text("#mealL");ok("her dish in the week","Butter pasta" in t and "Toss with butter" in t and "Index" not in t)
    await g.click("#mealBuy");await g.click("#mealDays");ok("week to list and tasks",await J("[...S.tasks.values()].some(t=>t.title=='Cook Butter pasta')"))
    await g.click("#mealGo");ok("planner may pick her dish",await J("meal().d.includes('w1')"))
    await J("putD('w1',null)");await J("render()");ok("deleting it leaves the week sound",await J("meal().d.filter(dishOf).every(k=>k!='w1')"))
    await J("putMeal({mode:'goddess',b:2000000,n:14})");await g.click("#mealGo");print(await J("meal().d"))
    await b.close()
asyncio.run(main())
