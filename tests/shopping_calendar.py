# Runs the page in Chrome with a stand-in for the phone. Needs: pip install playwright, and Google Chrome.
import os,shutil
HERE=os.path.dirname(os.path.abspath(__file__));PAGE=os.path.join(HERE,"..","page","index.html");CHROME=shutil.which("google-chrome") or shutil.which("chromium")
import asyncio,json,datetime,re
from playwright.async_api import async_playwright
from unfold import UNFOLD
src=open(os.path.join(HERE,'basics.py')).read(); NAT=re.search(r"NAT='''(.*?)'''",src,re.S).group(1)
NAT=NAT.replace('"bell":false,"cal":false}','"bell":true,"cal":true,"calw":false,"nid":50,"evs":[]}').replace('cal:st.cal}','cal:st.cal,calw:st.calw}').replace('askCal(){st.cal=true;','askCal(){st.cal=st.calw=true;').replace('calendar:(a,b)=>','''shop:t=>{st.shop=t;k()},calendars:()=>'[{"id":"3","name":"Mine","main":true},{"id":"4","name":"Other","main":false}]',
eventSave(j){const e=JSON.parse(j);st.log=(st.log||[]).concat(["save "+(e.id||"new")+" "+e.title+" "+new Date(e.from).toISOString()]);if(e.id){const o=st.evs.find(x=>x.eid==e.id);if(!o)return"gone";Object.assign(o,mk(e.id,e));k();return e.id}const id=String(++st.nid);st.evs.push(mk(id,e));k();return id},
eventDelete(id,b,one){st.log=(st.log||[]).concat(["del "+id+(one?" one":" all")]);if(one)st.evs=st.evs.filter(x=>!(x.eid==id&&x.begin==b));else st.evs=st.evs.filter(x=>x.eid!=id);k();return true},
calendar:(a,b)=>JSON.stringify(st.evs.filter(x=>x.begin>=a&&x.begin<b)),old:(a,b)=>''').replace('window.Native=','const mk=(id,e)=>({id:id+"-"+e.from,eid:id,begin:e.from,rec:!!e.rec,orig:"",org:e.org||"",status:"confirmed",summary:e.title,description:e.text||"",location:e.loc||"",start:{dateTime:new Date(e.from).toISOString()},end:{dateTime:new Date(e.to).toISOString()}});window.__mk=mk;window.Native=')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":412,"height":892},timezone_id="Asia/Ho_Chi_Minh");g=await c.new_page();g.on("pageerror",lambda e:print("ERR",e))
    await g.clock.install(time=datetime.datetime.fromisoformat("2026-12-30T09:40:00+07:00"));await g.add_init_script(NAT+UNFOLD)
    await g.goto("file://"+PAGE+"");await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}")
    await g.evaluate('''()=>{const z=t=>new Date(t+":00+07:00").getTime();const add=(id,t,a,b,x)=>__s.evs.push(__mk(id,{title:t,from:z(a),to:z(b),...x}));
     add("9","Team call","2027-01-04T14:00","2027-01-04T15:30",{rec:1,text:"https://us06web.zoom.us/j/111"});add("9","Team call","2027-01-11T14:00","2027-01-11T15:30",{rec:1,text:"https://us06web.zoom.us/j/111"});add("8","Weekly","2027-01-04T14:00","2027-01-04T16:00",{rec:1,org:"boss@x.org",text:"https://us06web.zoom.us/j/111"});add("7","Lunch","2026-12-31T12:00","2026-12-31T13:00")}''')
    await g.clock.run_for(1000);await g.evaluate("__resume()");await g.clock.run_for(500)
    await g.fill("#shopBox","1. Rice 5kg 180k\n- dish soap, coffee 95.000đ\nHeadphones 1tr2\nUSB 3.0 hub 250000\nMilk 1,5l");await g.click("#shopAdd button");await g.clock.run_for(300)
    print(await g.inner_text("#shopSum"),"|",[x.replace("\n"," = ") for x in await g.locator("#shopL .tt").all_inner_texts()])
    print(await g.inner_text("#paySay"),"|",(await g.inner_text("#payA")).replace("\n"," / "));await g.select_option("#pay","5");await g.clock.run_for(300);print(await g.inner_text("#paySay"))
    await g.click("#pOn");await g.clock.run_for(1500);print(await g.inner_text("#paySay"),"| toast:",await g.inner_text("#tmsg"));await g.locator("#shopL .ck").first.click();await g.clock.run_for(1500)
    await g.select_option("#pay","31");await g.clock.run_for(1500);print(await g.evaluate("__s.log"));print("later:",[x.replace("\n"," ") for x in await g.locator("#later .tt").all_inner_texts()]);print("rem",await g.evaluate("JSON.parse(__s.remind).filter(x=>/Shop/.test(x.title)).map(x=>x.title+' '+x.text)"),await g.evaluate("__s.shop"))
    
    # new entry, delete w/ undo, delete one, invite
    await g.fill("#box","Dentist tomorrow 3pm 45m");await g.click("#calAdd");await g.clock.run_for(600);print("toast:",await g.inner_text("#tmsg"))
    await g.click("#later .tt:has-text('Lunch')");await g.locator("[data-e=one]").click();await g.click("#undo");await g.clock.run_for(9000);print("undone:",await g.locator("#later .tt:has-text('Lunch')").count())
    await g.click("#later .tt:has-text('Lunch')");await g.locator("[data-e=one]").click();await g.clock.run_for(9000);print("gone:",await g.locator("#later .tt:has-text('Lunch')").count())
    await g.evaluate("document.querySelectorAll('#dX input').forEach(c=>c.checked||c.click())");await g.click("#dTidy summary");await g.click("#tidy");print("tidy:",(await g.inner_text("#tidyL")).replace("\n"," | "));
    await g.locator("[data-t='0a']").click();await g.clock.run_for(200);print("after:",await g.inner_text("#tidyL"));await g.evaluate("__pause()");await g.clock.run_for(2000);print(await g.evaluate("__s.log.slice(-4)"),await g.evaluate("__s.evs.map(x=>x.summary)"))
    # external delete, widget tick, empty
    await g.evaluate("(()=>{const i=JSON.parse(__s.shop).items[0].id;__s.taken=JSON.stringify([{id:i,at:Date.now()}]);__resume()})()");await g.clock.run_for(1500);print("tick:",await g.inner_text("#shopSum"),await g.evaluate("__s.log.slice(-1)"))
    for _ in range(await g.locator("#shopL .ck:not(.on)").count()): await g.locator("#shopL .ck:not(.on)").first.click()
    await g.clock.run_for(1500);print("empty:",await g.evaluate("__s.log.slice(-1)"),(await g.inner_text("#payA")).replace("\n"," / "));await g.locator("#shopDone .ck").first.click();await g.clock.run_for(1500);print("again:",await g.evaluate("__s.log.slice(-1)"))
    await g.evaluate("__s.evs=[]");await g.locator("#shopL .ck:not(.on)").first.click();await g.locator("#shopDone .ck").nth(1).click();await g.clock.run_for(1500);print("ext:",await g.inner_text("#tmsg"),"|",await g.inner_text("#paySay"))
    await g.click("#pNow");await g.clock.run_for(300);print("today:",(await g.inner_text("#today"))[:60].replace("\n"," "));await g.reload();await g.add_style_tag(content="".join(f"body:not(#z):not(#z) .{c}:not([hidden]){{display:revert!important}}" for c in("day","home","shop","more"))+"#nav{display:none}");await g.clock.run_for(1000);print("reload",await g.locator("#shopL li").count(),await g.evaluate("document.documentElement.scrollWidth-innerWidth"))
    await b.close()
asyncio.run(main())
