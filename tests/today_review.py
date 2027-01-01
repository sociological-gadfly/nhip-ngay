"""Mobile-first regression tests for the Today navigation review.

Runs the real page in Chromium with a stand-in for the Android bridge.
No user data, network access, or signing key required.
"""
import asyncio, datetime, json, os, re, shutil, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / "page/index.html"
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
NAT = re.search(r"NAT='''(.*?)'''", (HERE / "basics.py").read_text(), re.S).group(1)
NAT = NAT.replace("localStorage['nhip-view']??='may'", "localStorage['nhip-view']??='bep'")
WHEN = datetime.datetime.fromisoformat("2027-01-01T09:00:00+07:00")
SET = {"wake":"06:00","wind":"22:00","cal":False,"glasses":8,"guests":False,"care":[]}

def task(title, due=None, rep=None, tag=None):
    return {"title":title,"due":due,"rep":rep,"tag":tag,"time":None,"mins":None,"at":int(WHEN.timestamp()*1000),"spent":0}

async def main():
    preview = os.environ.get("NHIP_PREVIEW")
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        # Use a temp page for state access only; app behavior is otherwise unchanged.
        with tempfile.TemporaryDirectory() as d:
            src = PAGE.read_text().replace("script-src 'unsafe-inline'", "script-src 'unsafe-inline' 'unsafe-eval'")
            last = src.rindex("}\n</script>")
            file = Path(d) / "index.html"
            file.write_text(src[:last] + ";window.__t=x=>eval(x)\n" + src[last:])

            async def context(width=412, height=892, phone=True, example=False, dark=False):
                c = await browser.new_context(viewport={"width":width,"height":height},
                                              timezone_id="Asia/Ho_Chi_Minh", color_scheme="dark" if dark else "light")
                g = await c.new_page()
                errors = []
                g.on("pageerror", lambda e: errors.append(str(e)))
                await g.clock.install(time=WHEN)
                records = {"meta/set":SET,"tasks/backlog":task("An old undated task"),
                           "tasks/tomorrow":task("A future task","2027-01-02"),
                           "tasks/repeat":task("Morning walk",rep=[5])}
                if example:
                    records.update({
                        "tasks/one":task("Read one research paper","2027-01-01",tag="research"),
                        "tasks/two":task("Prepare the next IELTS lesson","2027-01-01",tag="teaching"),
                    })
                if phone:
                    payload = json.dumps({"store":json.dumps(records),"taken":"[]","bell":True,"cal":False})
                    await g.add_init_script("if(!sessionStorage.s)sessionStorage.s="+json.dumps(payload))
                    await g.add_init_script(NAT)
                else:
                    await g.add_init_script("if(!localStorage.nhip)localStorage.nhip="+json.dumps(json.dumps(records)))
                    await g.add_init_script("localStorage['nhip-view']='bep'")
                await g.goto(file.as_uri())
                await g.clock.run_for(1200)
                return c,g,errors

            async def state(g, expr):
                return await g.evaluate("x=>window.__t(x)", expr)
            async def add(g,line):
                await g.fill("#box",line)
                await g.press("#box","Enter")
                await g.clock.run_for(300)

            c,g,errors = await context(example=True)
            assert await g.locator("#nav button").all_inner_texts() == ["Today","House","More"]
            assert await state(g,"vw") == "may"
            assert await g.is_visible("#today") and await g.is_visible("#add")
            assert not await g.is_visible("#ask") and not await g.is_visible("#cash")
            assert await g.locator("#today li").count() == 3
            assert await g.locator("#today").evaluate("e=>e.getBoundingClientRect().top") < 350
            assert not await g.locator("#laterW").evaluate("e=>e.open")
            assert "Later (2)" == await g.inner_text("#laterN")
            assert await g.locator("#today [data-do=start]").count() == 0
            if preview:
                await g.screenshot(path=str(Path(preview)/"Today_mobile.png"),full_page=False)
                await g.locator("#dailyTools").screenshot(path=str(Path(preview)/"Dashboard_tools.png"))
            # Plain capture, explicit backlog, recurrence and original data.
            await add(g,"Write one paragraph")
            assert await g.locator("#today .tt",has_text="Write one paragraph").count() == 1
            await add(g,"Read the archive later")
            assert await g.locator("#later .tt",has_text="Read the archive").count() == 1
            await add(g,"Send email tomorrow")
            assert await g.locator("#later .tt",has_text="Send email").count() == 1
            assert await state(g,"S.tasks.get('backlog').due") is None
            await g.locator("#today li",has_text="Write one paragraph").locator(".ck").click()
            await g.clock.run_for(250)
            assert await g.locator("#today .tt",has_text="Write one paragraph").count() == 0
            await g.click("#dDone summary")
            assert "Write one paragraph" in await g.inner_text("#done")
            await g.click("#undo")
            await g.clock.run_for(300)
            assert await g.locator("#today .tt",has_text="Write one paragraph").count() == 1
            # Move a task to Later and back via its detail view.
            await g.locator("#today .tt",has_text="Write one paragraph").click()
            await g.click("#today [data-do=backlog]")
            await g.clock.run_for(250)
            assert await g.locator("#later .tt",has_text="Write one paragraph").count() == 1
            await g.locator("#later .tt",has_text="Write one paragraph").click()
            await g.click("#later [data-do=tod]")
            await g.clock.run_for(250)
            assert await g.locator("#today .tt",has_text="Write one paragraph").count() == 1
            # House navigation: one tap to cutaway and one tap to each room.
            await g.click("#n-nha")
            await g.clock.run_for(250)
            assert await state(g,"vw")=="inside"
            if preview:
                await g.screenshot(path=str(Path(preview)/"House_mobile.png"))
            for view in ["thu","bep","tra","ngu","soan","sanh","san"]:
                await g.click(f"#rv .rm[data-go={view}]")
                await g.clock.run_for(250)
                assert await state(g,"vw")==view
                assert await g.evaluate("document.documentElement.scrollWidth<=innerWidth")
                await g.click("#n-may"); await g.clock.run_for(250)
                assert await state(g,"vw")=="may" and await g.is_visible("#today")
                await g.click("#n-nha"); await g.clock.run_for(250)
                assert await state(g,"vw")=="inside"
            await g.click("#rv .rm[data-go=may]")
            await g.clock.run_for(250)
            assert await state(g,"vw")=="may"
            # Existing focus and water controls from the compact dashboard.
            await g.click("#waGo2"); await g.clock.run_for(250)
            assert await state(g,"glasses()")==1
            await g.click("#undo"); await g.clock.run_for(250)
            assert await state(g,"glasses()")==0
            await g.click("#pomGo2"); await g.clock.run_for(1000)
            assert await state(g,"pomNow().on") and await state(g,"S.pom.at")>0
            await g.clock.run_for(25*60000+1000)
            assert await state(g,"HS.sess().length")==1
            await g.click("#n-may")
            # Morning questions available only by choice; list stays visible.
            await g.click("#planArea summary")
            await g.wait_for_selector("#ask",state="visible",timeout=10000) # a fold says it has opened a moment later
            assert await g.is_visible("#ask") and await g.is_visible("#today")
            await g.click("#askNo"); await g.clock.run_for(250)
            assert not await g.is_visible("#ask")
            # Phone reload returns to Today, even from a room.
            await g.click("#n-nha"); await g.click("#rv .rm[data-go=bep]")
            await g.reload(); await g.clock.run_for(1200)
            assert await state(g,"vw")=="may" and await state(g,"HS.sess().length")==1
            assert not errors, errors
            await c.close()
            # Small phone, desktop and dark mode are all checked for overflow.
            for w,h,phone,dark in [(360,780,True,False),(1280,800,False,False),(412,892,True,True)]:
                c,g,errors=await context(w,h,phone,example=True,dark=dark)
                assert await state(g,"vw")=="may"
                assert await g.evaluate("document.documentElement.scrollWidth<=innerWidth")
                assert await g.locator("#today").evaluate("e=>e.getBoundingClientRect().top")<350
                if preview and dark:
                    await g.screenshot(path=str(Path(preview)/"Today_dark.png"))
                assert not errors,errors
                await c.close()
        await browser.close()
    print("PASS: Today, quick capture, Later, completion and undo, room navigation, focus, water, optional planning, reload, responsive layouts.")

if __name__=="__main__":
    asyncio.run(main())
