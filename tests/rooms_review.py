"""Phone-size UI review of the merged Today design plus room simplification.

Requires playwright and a Chromium executable. Fake Android storage only.
"""
import asyncio
import json
import tempfile
from pathlib import Path
from playwright.async_api import async_playwright
from today_review import PAGE, CHROME, NAT, WHEN, SET

# An undone purchase stays as a deletion marker, so that other devices drop it too.
LIVE="[...S.tx.values()].filter(x=>!x.del).length"

async def main():
    with tempfile.TemporaryDirectory() as d:
        src = PAGE.read_text().replace("script-src 'unsafe-inline'", "script-src 'unsafe-inline' 'unsafe-eval'")
        end=src.rindex("}\n</script>")
        file=Path(d)/"index.html"
        file.write_text(src[:end]+";window.__t=x=>eval(x)\n"+src[end:])
        async with async_playwright() as p:
            b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
            c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh")
            g=await c.new_page()
            errors=[]
            g.on("pageerror",lambda e:errors.append(str(e)))
            await g.clock.install(time=WHEN)
            seed={"meta/set":SET,"rt/am":{"l":["Wash face"]},"own/legacy":{"n":"Existing lipstick","c":"cosm","q":1}}
            payload=json.dumps({"store":json.dumps(seed),"taken":"[]","bell":True,"cal":False})
            await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(payload))
            await g.add_init_script(NAT)
            await g.goto(file.as_uri());await g.clock.run_for(1000)
            async def state(expr):
                return await g.evaluate("x=>window.__t(x)",expr)
            async def room(v):
                await g.click("#n-nha");await g.clock.run_for(300)
                await g.click(f"#rv .rm[data-go={v}]");await g.clock.run_for(300)
                assert await state("vw")==v
            async def opened(id):
                return await g.locator(id).evaluate("e=>e.open")
            await room("sanh")
            assert await g.is_visible("#shopBox")
            for id in ["#shopBought","#shopSchedule","#thingS","#ownS"]:
                assert not await opened(id),id
            await g.fill("#shopBox","Eggs 6 30k, desk lamp 200k, dish soap 20k, mystery object")
            await g.click("#shopAdd button");await g.clock.run_for(300)
            assert await state("wants().length")==4
            assert await g.locator("#shopL .tt").count()==4
            await room("bep")
            assert await g.locator("#shopL .tt").count()==1
            assert "Eggs" in await g.inner_text("#shopL")
            assert not await opened("#dMealPlan")
            await g.locator("#shopL li",has_text="Eggs").locator(".ck").click()
            await g.clock.run_for(300)
            assert await state("S.pan.size")==1
            assert await state(LIVE)==1
            assert await g.locator("#shopL .tt").count()==0
            assert await g.locator("#shopBoughtN").inner_text()=="Purchased (1)"
            await g.click("#shopBought summary")
            await g.locator("#shopDone li",has_text="Eggs").locator(".ck").click()
            await g.clock.run_for(300)
            assert await state("S.pan.size")==0
            assert await state(LIVE)==0
            await room("sanh")
            await g.locator("#shopL li",has_text="desk lamp").locator(".ck").click()
            await g.clock.run_for(300)
            assert await state("[...S.own.values()].filter(x=>x.c=='elec').length")==1
            assert await state(LIVE)==1
            await room("thu");await g.click("#ownS summary")
            assert "desk lamp" in await g.inner_text("#ownL")
            await room("soan")
            assert await g.is_visible("#mkL")
            assert not await opened("#dMakeover") and not await opened("#dWardrobe")
            # Opened in the Study, Belongings is still open here.
            assert await opened("#ownS");assert "Existing lipstick" in await g.inner_text("#ownL")
            await room("tra")
            assert await opened("#dVen") and not await opened("#dOutPlan") and not await opened("#dMap")
            await g.click("#n-may")
            assert await g.is_visible("#today")
            assert not errors,errors
            await c.close();await b.close()
    print("PASS: shared shopping list, Kitchen filter, pantry/ledger reversal, room storage, legacy inventory, optional modules and navigation.")
if __name__=="__main__":
    asyncio.run(main())
