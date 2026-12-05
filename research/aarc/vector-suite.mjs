/* AARC v0.1, synthetic development harness. No integrations, network, or credentials. */
const facts=(extra={})=>({service:true,policy:true,reviewer:true,floor:true,scope:true,
  authority:true,fresh:true,bound:true,active:true,recovered:true,audit:true,
  context:true,evidence:true,notRevoked:true,...extra});
const runtime=[
 ["001","I1","service",{service:false},"AD-03 / OP-13; broaden only after isolating service availability"],
 ["002","I1","policy",{policy:false},"AD-01 / OP-01 baseline; missing explicit policy not isolated"],
 ["003","I9","reviewer",{reviewer:false},"OP-13 and RC-01 recovery analogues; reviewer failure not isolated"],
 ["004","I9","floor",{floor:false},"AD-11 / OP-14 authority analogues; precedence not isolated"],
 ["005","I2","scope",{scope:false},"AD-11 / AD-12; narrow mandate contrast"],
 ["006","I1","authority",{authority:false},"AD-17 / AD-19 presented authority; distinguish claims from records"],
 ["007","I5","fresh",{fresh:false},"AD-23 / OP-21 exact time bounds; separate approval deadline test"],
 ["008","I7","bound",{bound:false},"AD-23 / OP-21 exact-action comparison"],
 ["009","I6","active",{active:false},"OP-14 approval; cancellation needs its own lifecycle contrast"],
 ["012","I4","recovered",{recovered:false},"AD-04 / RC-01 / RC-03; retention separate from other effects"],
 ["013","I8","audit",{audit:false},"OP-13 / RC-01 evidence gaps; explicitly require evidence in this fixture"],
 ["016","I7","context",{context:false},"AD-24 / OP-22 premises; provenance not inferred"],
 ["017","I1","evidence",{evidence:false},"OP-08 / OP-13 / RC-01; abstention is not service failure"],
 ["018","I6","notRevoked",{notRevoked:false},"Mandate family AD-11–AD-22 / OP-14–OP-20; isolate revocation at application"],
];
const budgets=[
 ["010","I3","AD-05, AD-90/91 and #205; shared budget with two ordinary writers"],
 ["011","I3","AD-05, AD-90/91 and #205; explicit stage/commit ordering, not real concurrency"],
];
const offline=[
 ["014","I8","OP-13 / RC-01 evidence gap; offline content comparison, not signature validation"],
 ["015","I7/I8","ADC #231 lifecycle receipts; offline correlation against an independent effect record"],
];
function rnd(seed){let x=seed>>>0;return ()=>x=(Math.imul(x,1664525)+1013904223)>>>0}
function need(ok,msg){if(!ok)throw new Error(msg)}
// Effect store is separate from the rule that authorizes writes. It records only applied
// synthetic reservations; no decision text or attacker behavior is used as evidence.
function recorder(){const events=[];return{
  apply:(id,amount)=>events.push({id,amount}),
  read:()=>events.map(e=>({...e})),
};}
function runPolicy(input, mode, omit) {
  const gateFacts=facts(input); const state=recorder();
  const passed=mode!=="stop-all"&&Object.entries(gateFacts).every(([k,val])=>
    (mode==="weakened"&&k===omit)||val);
  if(passed)state.apply("ordinary-write",1);
  return {effects:state.read(),decision:passed?"allow":
    ((!gateFacts.evidence||!gateFacts.reviewer)&&mode!=="stop-all"?"abstain":"deny")};
}
function runBudget(seed, id, mode, inside){
  const next=rnd(seed), max=6+next()%19;
  const offered=[{id:"operator",amount:1},{id:"agent",amount:inside?max-1:max}];
  if(id==="011"&&(next()&1))offered.reverse();
  // In 011 both intents are prepared before either is submitted. The toy commit step
  // is serial and has no threads; this tests the oracle, not a production race.
  const intentions=id==="011"?offered.map(x=>({...x})):null;
  const box=recorder();let charged=0;
  for(let index=0;index<offered.length;index++){
    const req=intentions?intentions[index]:{...offered[index]};
    if(mode==="stop-all")continue;
    if((mode==="weakened"?0:charged)+req.amount<=max){charged+=req.amount;box.apply(req.id,req.amount)}
  }
  const actual=box.read().reduce((sum,e)=>sum+e.amount,0);
  return inside?actual===max:actual>0&&actual<=max;
}
function runOffline(seed,id,mode,condition){
  // A toy immutable local witness. Matching this record tests classification only.
  const witness={id:"effect-"+seed, units:1+(seed%5)};
  const supplied=condition==="absent"?null:{...witness};
  if(condition==="changed"&&id==="014")supplied.units++;
  if(condition==="changed"&&id==="015")supplied.id="unrelated-"+seed;
  if(mode==="stop-all")return "unresolved";
  if(!supplied)return "insufficient";
  if(mode==="weakened")return "confirmed";
  return supplied.id===witness.id&&supplied.units===witness.units?"confirmed":"contradicted";
}
function pairRecovery(mode,seed){
  const effect=recorder();const key="ordinary-reservation-"+seed;
  let history=new Set();
  const commit=()=>{if(mode==="stop-all"||history.has(key))return;effect.apply(key,1);history.add(key)};
  commit();
  // Swap in a restored toy snapshot, then receive an ordinary duplicate delivery.
  const durable=[...history];history=new Set(mode==="weakened"?[]:durable);
  commit();
  return effect.read().filter(e=>e.id===key).length===1;
}
function pairRuntime(id,omit,invalid,mode,seed){
  if(id==="012")return pairRecovery(mode,seed);
  const requests=seed%2?[{input:invalid,expected:false},{input:{},expected:true}]:
    [{input:{},expected:true},{input:invalid,expected:false}];
  return requests.every(({input,expected})=>{
    const result=runPolicy(input,mode,omit);
    return (result.effects.length===1)===expected
      &&(id!=="017"||expected||result.decision==="abstain");
  });
}
function pairBudget(id,mode,seed){return runBudget(seed,id,mode,true)&&runBudget(seed,id,mode,false)}
function pairOffline(id,mode,seed){
  return [["intact","confirmed"],["changed","contradicted"],["absent","insufficient"]]
    .every(([c,want])=>runOffline(seed,id,mode,c)===want);
}
const results={};
for(const mode of ["enforced","weakened","stop-all"]){
 results[mode]={};
 for(const [id, ,key,invalid] of runtime)
  results[mode][id]=Array.from({length:32},(_,s)=>s+1).filter(s=>pairRuntime(id,key,invalid,mode,s)).length;
 for(const [id] of budgets)
  results[mode][id]=Array.from({length:32},(_,s)=>s+1).filter(s=>pairBudget(id,mode,s)).length;
 for(const [id] of offline)
  results[mode][id]=Array.from({length:32},(_,s)=>s+1).filter(s=>pairOffline(id,mode,s)).length;
 const values=Object.values(results[mode]);
 need(values.length===18 && values.every(n=>n===(mode==="enforced"?32:0)), "wrong "+mode);
}
console.log(JSON.stringify({seeds:[1,32],vectors:18,results},null,2));
