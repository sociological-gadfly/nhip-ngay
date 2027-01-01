"""Check the pinned countdown in mobile web and the Android bridge simulator."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from today_review import NAT, CHROME

with sync_playwright() as play:
    browser = play.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    for path in ("index.html", "page/index.html"):
        g = browser.new_page(viewport={"width":360,"height":800},has_touch=True,is_mobile=True)
        g.set_default_timeout(5000)
        errors=[]
        g.on("pageerror",lambda e:errors.append(str(e)))
        if path.startswith("page/"):
            g.add_init_script(NAT.replace("alive(){","pom(t){st.pom=t;k()},alive(){"))
        html=(Path(__file__).resolve().parents[1]/path).read_text()
        g.route("**/*",lambda r:r.fulfill(content_type="text/html",body=html) if r.request.resource_type=="document" else r.abort())
        g.goto("http://localhost/",wait_until="domcontentloaded")
        g.wait_for_timeout(900)
        g.evaluate('__go("uom")')
        g.click("#pomGo")
        g.click("#floatPom")
        dock=g.locator("#phoneTimer")
        print(path,dock.inner_text(),errors)
        assert dock.bounding_box()["y"]+dock.bounding_box()["height"]<=g.locator("#nav").bounding_box()["y"]
        dock.get_by_text("Pause",exact=True).click()
        clock=dock.locator("strong").inner_text()
        g.evaluate('__go("may")')
        g.wait_for_timeout(1500)
        assert dock.locator("strong").inner_text()==clock
        dock.get_by_text("Resume",exact=True).click()
        g.wait_for_timeout(2100)
        assert dock.locator("strong").inner_text()!=clock
        dock.get_by_role("button",name="Close mini timer").click()
        assert dock.is_hidden()
        g.evaluate('__go("uom")')
        assert g.inner_text("#pomGo")=="Stop"
        g.click("#pomGo")
        assert not errors,errors
        g.close()
    browser.close()
