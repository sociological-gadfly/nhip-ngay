// Run with node tests/purchase_links.js. Uses the production functions with
// in-memory records, so the classification, identity and reversal checks need
// no browser, network, user data or Android bridge. Rendered UI and real storage
// integration are covered separately by the Playwright scenarios.
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm"), assert=require("node:assert/strict");
const src=fs.readFileSync(path.join(__dirname,"../page/index.html"),"utf8");
function part(a,b){const start=src.indexOf(a),end=src.indexOf(b,start);assert(start>=0&&end>start, "source anchors "+a+" / "+b);return src.slice(start,end)}
const S={pan:new Map(),own:new Map(),tx:new Map()};
const at=Date.parse("2027-01-01T09:00:00+07:00");
const writes=[];
const ctx={S,assert,console,nw:()=>at,key:d=>d.toISOString().slice(0,10),flat:o=>JSON.stringify(o,(_,v)=>v&&typeof v=="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v),
  dKeyOf:n=>/rice|eggs?|tofu|milk|cá|gạo/.test(n)?"ingredient":"",guess:n=>/rice|eggs?|tofu|milk/.test(n)?"food":"other",
  parsePantry:n=>n?[{n,q:"1",u:"",x:""}]:[],ING:{egg:["Eggs","pc"]},
  putX:(c,k,v)=>{writes.push([c,k,v]);v==null?S[c].delete(k):S[c].set(k,v)},
  recOfTx:k=>S.tx.get(k)||null,spendAt:(k,v)=>{writes.push(["tx",k,v]);v==null?S.tx.delete(k):S.tx.set(k,v)}
};
vm.createContext(ctx);
vm.runInContext(part("const SHOP_DESTS=", "const wants=()=>")
  +part("function shopLinked(", "function addSpend(")
  +part("const eats=i=>", "const dKeyOf=n=>")
  +";globalThis.route=shopDest;globalThis.buy=bought;",ctx);
const route=ctx.route,buy=ctx.buy;
const purchase=(id,n,p=null,dest)=>({id,n,p,...(dest?{dest}:{})});
for (const [n,want] of [["Rice cooker","appl"],["Milk","food"],["eggs 6","food"],["dish soap","none"],["sunscreen","none"],["Desk lamp","elec"],["notebook","stat"],["Book","book"],["Bedding","bed"],["Teapot","tea"],["Mystery purchase","unsorted"]]) assert.equal(route({n}),want,n);
assert.equal(route({n:"rice cooker",dest:"none"}),"none");
assert.equal(route({n:"mystery"}, "food"),"food");
assert.equal(route({n:"cream",ik:"egg"}),"food");
const eggs=purchase("eggs","eggs 6",30000);
buy(eggs,true,at);buy(eggs,true,at);
assert.equal(S.pan.size,1);assert.equal(S.tx.size,1);assert.equal(S.own.size,0);
assert.equal(writes.filter(x=>x[0]=="tx").length,1,"one estimated expense per purchase");
buy(eggs,false,at);assert.equal(S.pan.size,0);assert.equal(S.tx.size,0);
const lamp=purchase("lamp","desk lamp",200000);
buy(lamp,true,at);buy(lamp,true,at);
assert.equal(S.own.get("shop_lamp").c,"elec");
assert.equal(S.own.size,1);assert.equal(S.tx.size,1);
const base=S.own.get("shop_lamp");
S.own.set("shop_lamp",{...base,loc:"Study drawer"});
S.tx.set("slamp",{n:"desk lamp",p:180000,est:0});
buy(lamp,false,at);
assert.equal(S.own.get("shop_lamp").loc,"Study drawer","manual edits survive unchecking");
assert.equal(S.own.get("shop_lamp").fromShop,undefined);
assert.equal(S.tx.get("slamp").p,180000,"confirmed ledger amount preserved");
buy(lamp,true,at);
assert.equal(S.own.size,1);assert.equal(S.tx.get("slamp").p,180000,"reticking must not overwrite confirmed price");
const other=purchase("unknown","something new");
const soap=purchase("soap","dish soap",18000);
buy(other,true,at);buy(soap,true,at);
assert.equal(S.own.size,1);assert.equal(S.pan.size,0);assert.equal(S.tx.size,2);
const kettle=purchase("kettle","kettle",190000);
buy(kettle,true,at);assert.equal(S.own.get("shop_kettle").c,"appl");
buy(kettle,false,at);assert(!S.own.has("shop_kettle"));
const tofu=purchase("tofu","tofu 300g");
buy(tofu,true,at);S.pan.set("stofu",{...S.pan.get("stofu"),q:"2",x:"2027-01-05"});
buy(tofu,false,at);assert.equal(S.pan.get("stofu").q,"2");assert.equal(S.pan.get("stofu").x,"2027-01-05");
S.pan.set("slegacy",{id:"slegacy",n:"rice",q:"3"});
buy(purchase("legacy","rice",null),false,at);
assert(S.pan.has("slegacy"),"unverified legacy stock not silently deleted");
console.log("PASS: destination inference, shared source identities, duplicate prevention, unknown and unpriced items, preserved manual inventory and ledger edits, undo of automatic records, legacy preservation.");
