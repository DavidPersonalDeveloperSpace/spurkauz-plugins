const el=id=>document.getElementById(id);
const show=(id,on)=>el(id).hidden=!on;
const put=(id,t)=>el(id).textContent=t;
const add=(parent,tag,t,cl="")=>{const b=document.createElement(tag);b.className=cl;b.textContent=t;parent.append(b);return b};
const demo=()=>checked({version:1,karten:JSON.parse(el("demo").textContent),verlauf:[]});
const storageKey="spurkauz.lernen.1";
let state=demo(), queue=[], exam=false, pos=0, phase="", reviewed=0, timer, start=0, seconds=0;
const dateText=t=>t.split("-").reverse().join(".");
function save(){
  if(!el("remember").checked)return;
  try{localStorage.setItem(storageKey,JSON.stringify(state))}
  catch{put("message","Browser konnte nicht speichern. Bitte als JSON exportieren.");el("remember").checked=false}
}
function forget(){
  try{localStorage.removeItem(storageKey)}
  catch{put("message","Gerätespeicher blockiert. Alte Daten ggf. in den Browsereinstellungen löschen.")}
}
try{
 const old=localStorage.getItem(storageKey);
 if(old){state=checked(JSON.parse(old));el("remember").checked=true}
}catch{put("message","Kein gespeicherter Stand verfügbar. Ein JSON-Export funktioniert auch ohne Browserspeicher.")}
el("remember").onchange=()=>{
 if(el("remember").checked)save();
 else forget();
};
function home(){
  show("session",false);
  for(const id of ["home","new","files","store"])show(id,true);
  const items=schedule(state), due=items.filter(x=>x.due<=day()), weak=items.filter(x=>x.stand>=0&&x.stand<3);
  const list=el("agenda"), material=el("material"), history=el("trail");
  for(const root of [list,material,history])root.replaceChildren();
  put("headline",state.karten.length+(state.karten.length===1?" Karte  /  ":" Karten  /  ")+due.length+" heute fällig");
  const groups=new Map();
  el("bytopic").replaceChildren();
  for(const entry of items){
    const topic=entry.card.thema;
    if(!groups.has(topic))groups.set(topic,[]);
    groups.get(topic).push(entry.stand);
  }
  if(state.verlauf.length)for(const [topic,values] of groups){
    const seen=values.filter(x=>x>=0).length,strong=values.filter(x=>x===3).length;
    const row=add(el("bytopic"),"div","");
    add(row,"b",topic);
    const meter=add(row,"meter","");meter.max=values.length;meter.value=strong;
    meter.setAttribute("aria-label",topic+" selbständig");
    add(row,"span",strong+" selbständig · "+(seen-strong)+" üben · "+(values.length-seen)+" neu");
  }
  put("weak",!state.verlauf.length?"Erste Runde":weak.length?weak.length+(weak.length===1?" Karte vertiefen":" Karten vertiefen"):"Keine offenen Lücken");
  const weakest=[...new Set(weak.map(x=>x.card.thema))];
  put("advice",weak.length?"Beginne mit "+weakest.slice(0,3).join(", ")+".":items.some(x=>x.stand<0)?"Übe zuerst die neuen Fälle und prüfe jede Begründung.":"Wiederhole zur nächsten Fälligkeit, dann mit einer neuen Variante.");
  el("review").disabled=!due.length;el("focus").disabled=!weak.length;
  const texts=new Set();
  for(const x of items){
    const c=x.card,row=add(list,"div","","entry");
    add(row,"b",c.thema);add(row,"p",c.frage);
    add(row,"small",(x.stand===-1?"Neu":labels[x.stand])+" · "+(x.due<=day()?"heute fällig":dateText(x.due)));
    const ref=c.stelle+" — "+c.quelle;
    if(!texts.has(ref)){add(material,"p",ref);texts.add(ref)}
  }
  const lookup=new Map(state.karten.map(c=>[c.id,c]));
  for(const r of state.verlauf.slice(-100).reverse())add(history,"p",dateText(r.tag)+" · "+lookup.get(r.id).frage+" · "+labels[r.stand]);
  if(state.verlauf.length>100)add(history,"p","Die letzten 100 Bewertungen sind hier sichtbar. Der Export enthält alle.");
  if(!state.verlauf.length)add(history,"p","Noch keine Bewertungen.");
}
function clock(){
  seconds=Math.floor((Date.now()-start)/1000);
  put("clock",Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0"));
}
function begin(type){
  let items=schedule(state);
  if(type==="due")items=items.filter(x=>x.due<=day());
  if(type==="weak")items=items.filter(x=>x.stand>=0&&x.stand<3);
  queue=items.slice(0,+el("length").value).map(x=>({c:x.card,a:"",b:"",hint:false}));
  if(!queue.length)return;
  pos=0;reviewed=0;exam=el("mode").selectedIndex===1;
  for(const id of ["home","new","files","store"])show(id,false);
  show("session",true);start=Date.now();clock();timer=setInterval(clock,1000);ask();
}
function ask(review=false){
  const r=queue[pos], c=r.c;
  phase=review?"grade":"question";
  put("stage",(review?"Auswertung":exam?"Prüfung":"Üben")+" · "+(pos+1)+" / "+queue.length);
  put("q",c.frage);put("source",c.stelle+" — "+c.quelle);put("variant",c.nachfrage);
  for(const [id,value] of [["notes",r.a],["second",r.b]]){el(id).value=value;el(id).readOnly=review}
  show("extra",review);show("source",review);show("key",review);
  show("hint",!exam&&!review);show("next",!review);put("next","Zur Nachfrage →");
  if(review){
    put("answer",c.loesung);put("ref",c.stelle);
    el("grades").replaceChildren();
    labels.forEach((label,i)=>{
      const b=add(el("grades"),"button",label);
      b.disabled=r.hint&&i>1;b.onclick=()=>grade(i);
    });
  }
  el("q").focus();
}
el("hint").onclick=()=>{queue[pos].hint=true;show("source",true);show("hint",false)};
el("next").onclick=()=>{
  const r=queue[pos];
  if(phase==="question"){
    r.a=el("notes").value;el("notes").readOnly=true;phase="extra";show("extra",true);
    put("next",!exam?"Auflösen":pos===queue.length-1?"Zur Auswertung →":"Nächste Frage →");el("second").focus();return;
  }
  r.b=el("second").value;
  if(!exam)ask(true);
  else if(++pos===queue.length){clearInterval(timer);pos=0;ask(true)}
  else ask();
};
function grade(i){
  if(phase!=="grade")return;
  const r=queue[pos];
  if(state.verlauf.length>=20000){put("message","Der Verlauf ist voll. Exportiere ihn und beginne eine neue Kartei.");finish();return}
  state.verlauf.push({id:r.c.id,tag:day(),stand:i});
  r.score=i;reviewed++;save();
  if(++pos===queue.length)finish();
  else ask(exam);
}
function finish(){
  clearInterval(timer);phase="";
  const result=reviewed+" von "+queue.length+" bewertet · "+queue.filter(r=>r.score===3).length+" selbständig. Dauer "+el("clock").textContent+".";
  queue=[];el("notes").value=el("second").value="";home();
  if(el("message").textContent)return;
  put("message",result+" "+(el("remember").checked?"Gerätespeicher aktiv.":"Stand bei Bedarf als JSON exportieren."));
  window.scrollTo(0,0);
}
el("quit").onclick=()=>{if(confirm("Runde beenden? Nur bewertete Karten bleiben im Plan."))finish()};
for(const [id,type] of [["begin","all"],["review","due"],["focus","weak"]])el(id).onclick=()=>{put("message","");begin(type)};
el("backup").onclick=()=>{
 const link=document.createElement("a");
 link.href=URL.createObjectURL(new Blob([JSON.stringify(state,null,2)],{type:"application/json"}));
 link.download="Spurkauz-Lernstand-"+day()+".json";link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000);
};
function change(next){
 state=next;put("message","Kartei aktualisiert.");save();home();
}
el("load").onclick=()=>el("file").click();
el("file").onchange=async()=>{
 const file=el("file").files[0];if(!file)return;
 try{
  if(file.size>25000000)throw new Error("Datei ist zu groß.");
  const pack=checked(JSON.parse(await file.text()));
  if(!queue.length&&confirm(pack.karten.length+" Karten und "+pack.verlauf.length+" Einträge laden? Dies ersetzt die aktuelle Kartei."))change(pack);
 }catch(e){put("message",e instanceof SyntaxError?"JSON konnte nicht gelesen werden.":e.message)}
 el("file").value="";
};
el("clear").onclick=()=>{
 if(!confirm("Alle eigenen Karten und Bewertungen auf diesem Gerät entfernen und die Demo laden?"))return;
 el("remember").checked=false;forget();change(demo());el("form").reset();
};
const names=["Thema","Fundstelle","Quellenauszug","Frage","Nachfrage mit einer Änderung","Lösung zu beiden Fragen"];
fields.forEach((k,i)=>{
 const lab=add(el("fields"),"label",names[i]);
 const input=add(lab,i<2?"input":"textarea","");input.name=k;input.required=true;input.maxLength=3000;
});
el("new").onclick=()=>el("edit").showModal();el("close").onclick=()=>el("edit").close();
el("form").onsubmit=e=>{
 e.preventDefault();const card=Object.fromEntries(new FormData(el("form")));card.id="k"+Date.now().toString(36);
 const fresh=el("own").checked;
 try{
  const next=checked({version:1,karten:fresh?[card]:[...state.karten,card],verlauf:fresh?[]:state.verlauf});
  if(fresh&&!confirm("Kartei inklusive Verlauf ersetzen?"))return;
  el("edit").close();el("form").reset();change(next);
 }catch(err){alert(err.message)}
};
home();
