# Draws the app icon and the widget previews. Run it from the top folder.
import asyncio
from playwright.async_api import async_playwright
G='<g fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M72 24 78 13 87 9M72 38 66 49 73 55M42 23 33 13 24 12M42 39 48 50 40 56"/></g><path fill="{c}" d="M30 26C18 24 14 36 1 25 8 46 22 42 34 38 48 43 60 41 70 38 78 38 80 42 90 42 104 42 114 36 116 31 114 26 104 20 90 20 80 20 78 24 70 24 58 20 44 20 30 26Z"/><circle fill="#f8d568" cx="101" cy="24" r="3"/><circle fill="#f8d568" cx="101" cy="38" r="3"/>'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    async def shot(html,w,h,out):
      g=await b.new_page(viewport={"width":w,"height":h});await g.set_content('<style>*{margin:0;box-sizing:border-box}body{background:transparent;font-family:sans-serif}</style>'+html);await g.screenshot(path=out,omit_background=True);await g.close()
    await shot(f'<svg width="192" height="192" viewBox="0 0 192 192"><rect x="4" y="4" width="184" height="184" rx="46" fill="#f8d568"/><g transform="translate(96 96) rotate(-45) scale(1.22) translate(-58 -32)">{G.replace("{c}","#14594f")}</g></svg>',192,192,'src/main/res/mipmap-xxxhdpi/icon.png')
    await shot('<div style="width:400px;height:250px;background:#14594f;border-radius:48px;padding:32px 38px;color:#fff6da;position:relative"><div style="font-size:26px;color:#c9ddd2">Next</div><div style="font-size:40px;font-weight:700;margin-top:4px">Read one paper</div><div style="position:absolute;left:38px;bottom:48px;font-size:25px;color:#c9ddd2">About 30 min</div><div style="position:absolute;right:34px;bottom:30px;background:#f8d568;color:#14231f;border-radius:44px;font-size:28px;font-weight:700;padding:20px 38px">Done</div></div>',400,250,'src/main/res/drawable-nodpi/preview.png')
    rows=''.join(f'<div style="display:flex;align-items:center;gap:22px;font-size:32px;height:72px"><i style="width:38px;height:38px;border:4px solid #f8d568;border-radius:8px"></i>{n}</div>' for n in ['Rice','Dish soap','Coffee'])
    await shot(f'<div style="width:400px;height:330px;background:#14594f;border-radius:48px;padding:28px 38px;color:#fff6da"><div style="font-size:26px;color:#c9ddd2;margin-bottom:8px">Shopping, 3 left</div>{rows}</div>',400,330,'src/main/res/drawable-nodpi/previewshop.png')
    await b.close()
asyncio.run(main())
