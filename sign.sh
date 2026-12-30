#!/bin/bash
# Signs page/index.html and makes the website from it, so that the app on the phone accepts it as an update. Needs key.jks and key.pass.
# Before: raise the number in <meta name="nhip" content="…"> and write what changed as "note" in page/latest.json.
set -e
cd "$(dirname "$0")"; unset JAVA_TOOL_OPTIONS
build=$(grep -oP '<meta name="nhip" content="\K\d+' page/index.html); needs=$(grep -oP 'data-needs="\K\d+' page/index.html)
python3 - "$build" "$needs" <<'P'
import json,sys
p='page/latest.json';d=json.load(open(p,encoding='utf-8'));d['build'],d['needs']=int(sys.argv[1]),int(sys.argv[2])
open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
P
openssl pkcs12 -in key.jks -nocerts -nodes -passin file:key.pass 2>/dev/null | openssl dgst -sha256 -sign /dev/stdin page/index.html | base64 -w0 > page/index.html.sig
# The website, at the top folder: the same page, plus what a browser needs to install it.
python3 - <<'P'
s=open('page/index.html',encoding='utf-8').read();a='<meta name="viewport"'
assert s.count(a)==1
open('index.html','w',encoding='utf-8').write(s.replace(a,'<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<meta name="theme-color" content="#14594f">\n'+a))
P
echo "Signed page $build"
