#!/bin/bash
# Builds download/Nhip-ngay.apk with plain tools: aapt, javac, dalvik-exchange, zipalign, apksigner.
set -e
# key.jks signs the app and its updates, key.pass holds its password. Neither belongs in the repository.
cd "$(dirname "$0")"; J=/usr/lib/android-sdk/platforms/android-23/android.jar; unset JAVA_TOOL_OPTIONS
rm -rf out; mkdir -p out/gen out/cls download; mkdir -p src/main/assets; cp page/index.html src/main/assets/index.html
aapt package -f -m -J out/gen -M src/main/AndroidManifest.xml -S src/main/res -I $J
javac -nowarn -source 8 -target 8 -encoding UTF-8 -bootclasspath $J -d out/cls out/gen/vn/nhip/ngay/R.java src/main/java/vn/nhip/ngay/*.java
dalvik-exchange --dex --min-sdk-version=26 --output=out/classes.dex out/cls
aapt package -f -0 arsc -M src/main/AndroidManifest.xml -S src/main/res -A src/main/assets -I $J -F out/raw.apk
(cd out && aapt add raw.apk classes.dex >/dev/null)
zipalign -f -p 4 out/raw.apk out/aligned.apk
[ -f key.pass ] || head -c 18 /dev/urandom | base64 > key.pass
[ -f key.jks ] || keytool -genkeypair -keystore key.jks -storepass:file key.pass -alias nhip -keyalg RSA -keysize 2048 -validity 12000 -dname "CN=Nhip ngay" 2>/dev/null
apksigner sign --ks key.jks --ks-pass file:key.pass --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true --out download/Nhip-ngay.apk out/aligned.apk; rm -f download/*.idsig
apksigner verify --verbose download/Nhip-ngay.apk | head -5
