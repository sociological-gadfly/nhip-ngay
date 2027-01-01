# The website is the phone page plus what a browser needs to install it. Publishing the phone page alone changes only its number.
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;HEAD=re.compile(r'<link rel="manifest"[^>]*>\n<link rel="icon"[^>]*>\n<meta name="theme-color"[^>]*>\n')
text=lambda p:re.sub(r'(<meta name="nhip" content=")\d+',r'\1',(ROOT/p).read_text(encoding="utf-8"))
web,n=HEAD.subn("",text("index.html"));same=web==text("page/index.html")
print("ok " if n==1 else "BAD","the website can be installed");print("ok " if same else "BAD","the website and the phone page are the same");sys.exit(n!=1 or not same)
