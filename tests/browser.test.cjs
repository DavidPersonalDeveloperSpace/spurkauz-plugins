const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");
const {checkTimes} = require("../docs/assets/studio.js");
const read = f => fs.readFileSync(path.join(__dirname, "..", f), "utf8");
const sample = read("plugins/schnittkontrolle/skills/schnittkontrolle/assets/probe.srt").trim();
test("Browserdemo verwendet dieselbe Untertitelprobe", () => {
  assert.ok(read("docs/index.html").includes(sample));
  const result = checkTimes(sample, 5000);
  assert.equal(result.length, 2);
  assert.match(result[0], /200 ms/);
  assert.match(result[1], /600 ms/);
});
test("Aneinandergrenzende Untertitel und ein Ende exakt an der Grenze passen", () => {
  const clean = sample.replace("01,200", "01,400").replace("05,600","05,000");
  assert.deepEqual(checkTimes("\ufeff"+clean.replace(/\n/g,"\r\n"),5000), []);
});
test("Formatierung allein ist in beiden Browserdemos kein Untertitel", () => {
  assert.ok(read("docs/start.html").includes(checkTimes.toString()));
  const header = "1\n00:00:00,000 --> 00:00:01,000\n";
  for (const enabled of [false, true]) {
    for (const body of ["", "<i></i>", "<B> </B>", '<font color="red"><u> </u></font>']) {
      assert.deepEqual(checkTimes(header + body, 1000, enabled), ["Block 1 – Text fehlt."]);
    }
    for (const body of ["<i>Hallo</i>", "2 < 3", "<b></b>\nHallo"]) {
      assert.deepEqual(checkTimes(header + body, 1000, enabled), []);
    }
  }
});
test("Ohne Clipdauer bleiben Überlappungen und Lesetempo prüfbar", () => {
  const findings = checkTimes(sample, null, true);
  assert.equal(findings.length, 1);
  assert.match(findings[0], /200 ms/);
  const late = "1\n00:00:12,000 --> 00:00:13,000\n";
  assert.deepEqual(checkTimes(late + "Ende", null, true), []);
  assert.match(checkTimes(late + "x".repeat(18), null, true)[0], /Zeichen\/s/);
  assert.match(checkTimes(late + "Ende", 12000, true)[0], /1000 ms/);
  assert.match(checkTimes(late + "x".repeat(100000), null, true)[0], /100.000/);
  for (const limit of [0, -1, 0.1, NaN, undefined]) {
    assert.match(checkTimes(sample, limit)[0], /positive/);
  }
});
test("Die Einzeldatei erlaubt genau das integrierte Skript und Stylesheet", () => {
  const html = read("docs/start.html");
  const policy = html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/)[1];
  for (const tag of ["script", "style"]) {
    const body = html.split("<" + tag + ">")[1].split("</" + tag + ">")[0];
    const hash = require("node:crypto").createHash("sha256").update(body).digest("base64");
    assert.ok(policy.split("; ").includes(tag + "-src 'sha256-" + hash + "'"));
    if (tag === "script") new (require("node:vm").Script)(body);
  }
  assert.ok(policy.includes("connect-src 'none'"));
  assert.ok(policy.includes("form-action 'none'"));
});
test("Der SRT-Direktlink zeigt die Dateiauswahl vor dem leeren Textfeld", () => {
  const html = read("docs/start.html");
  assert.equal(html.match(/id="srt"/g).length, 1);
  assert.match(html, /<summary id="srt">[\s\S]*?<input id="localSrt"[\s\S]*?<label for="srtText">[\s\S]*?<textarea [^>]*id="srtText"/);
  const fields = new Map();
  function field(id) {
    if (!fields.has(id)) fields.set(id, {querySelectorAll: () => [], scrollIntoView() {}});
    return fields.get(id);
  }
  field("srtText").value = field("srtText").defaultValue = sample;
  field("length").value = "5000";
  require("node:vm").runInNewContext(html.split("<script>")[1].split("</script>")[0], {
    document: {getElementById:field, querySelectorAll:()=>[]},
    window: {addEventListener() {}}, location: {hash:"#srt"}
  });
  assert.equal(field("own").open, true);
  assert.equal(field("srtText").value, "");
  assert.equal(field("length").value, "");
});
test("Eine lokale SRT ersetzt die Demo, ungültige Dateien lassen die Eingabe bestehen", async () => {
  const html = read("docs/start.html");
  const elements = new Map();
  function field(id) {
    if (!elements.has(id)) elements.set(id, {
      value: "", validity: {}, scrollIntoView() {}, querySelectorAll: () => []
    });
    return elements.get(id);
  }
  const picker = field("localSrt"), input = field("srtText"), duration = field("length");
  input.defaultValue = input.value = sample;
  duration.value = "5000";
  require("node:vm").runInNewContext(html.split("<script>")[1].split("</script>")[0], {
    document: {getElementById:field, querySelectorAll:()=>[]},
    window: {addEventListener() {}, scrollTo() {}}, location: {hash:"#schnittkontrolle"}, TextDecoder
  });
  async function load(name, data) {
    const bytes = typeof data === "string" ? new TextEncoder().encode(data) : data;
    picker.files = [{name, size:bytes.length, arrayBuffer:async()=>bytes.buffer}];
    await picker.onchange();
    return field("found").textContent;
  }
  const file = "1\n00:00:12,000 --> 00:00:13,000\n<i></i>";
  assert.match(await load("Film.SRT", file), /Block 1 – Text fehlt\.\nKein Vergleich/);
  assert.equal(duration.value, "");
  assert.equal(input.value, file);
  assert.equal(field("afterCheck").hidden, false);
  assert.match(await load("Film.txt", file), /Endung/);
  assert.match(await load("Film.srt", new Uint8Array([255])), /UTF-8/);
  assert.match(await load("Film.srt", "x".repeat(100001)), /zu groß/);
  assert.equal(field("afterCheck").hidden, true);
  assert.equal(input.value, file);
  assert.match(await load("Film.srt", file.replace("<i></i>", "<i>Hallo</i>")), /Keine Auffälligkeit/);
  const reading = load("Film.srt", file);
  input.value = "Bearbeitung";
  input.oninput();
  await reading;
  assert.equal(input.value, "Bearbeitung");
});
test("Unvollständige Texte und unzulässige Zeitangaben melden", () => {
  for (const bad of ["","1\n00:00:00,000 --> 00:00:01,000","1\n00:00:60,000 --> 00:00:71,000\nText",
    "1\n00:00:01,000 --> 00:00:00,000\nText",sample.replace("\n\n","\n")]){
    assert.ok(checkTimes(bad,5000).length > 0);
  }
  assert.ok(checkTimes(sample,NaN).length>0);
});

const {checked, schedule, day, plus} = require("../plugins/pruefgespraech/skills/pruefgespraech/assets/plan.js");
const cards=()=>JSON.parse(read("plugins/pruefgespraech/skills/pruefgespraech/assets/atelier.json"));
const deck=()=>({version:1,karten:cards(),verlauf:[]});
test("Lesbarkeit markiert zu lange Zeilen, hohe Dichte und drei Zeilen",()=>{
  const header="1\n00:00:00,000 --> 00:00:01,000\n";
  assert.deepEqual(checkTimes(header+"<i>12345678</i>\n12345678",1000,true),[]);
  assert.equal(checkTimes(header+"a".repeat(37)+"\nb\nc",1000,true).length,3);
  assert.equal(checkTimes(header+"a".repeat(37)+"\nb\nc",1000,false).length,0);
});
test("Alle erzeugten Seiten sind syntaktisch ausführbar und verwenden lokale Medien",()=>{
 for(const page of ["elf-sekunden","faehre","schliessfach","lernraum","bericht"]){
  const html=read("docs/"+page+".html");
  assert.doesNotMatch(html,/(?:src|href)="(?:https?:|file:|\/)|@@|fetch\(/);
  const scripts=[...html.matchAll(/<script>([\s\S]+?)<\/script>/g)];
  assert.equal(scripts.length,page==="bericht"?0:1);
  scripts.forEach(m=>assert.doesNotThrow(()=>new (require("node:vm").Script)(m[1])));
 }
});
test("Lernexport erlaubt keine persönlichen Antworten oder fremden Attribute",()=>{
 const d=deck();d.karten[0].antwort="darf nicht in den Export";d.verlauf=[{id:"atelier-1",tag:day(),stand:3,antwort:"darf nicht in den Export"}];
 assert.doesNotMatch(JSON.stringify(checked(d)),/darf nicht in den Export/);
 assert.equal(checked(d).karten.length,6);
});
test("Import weist verdoppelte, kaputte und fremde Karten ab",()=>{
 for(const edit of [d=>d.karten.push(d.karten[0]),d=>d.karten[0].stelle="",d=>d.karten[1].id="!",d=>d.verlauf.push({id:"fremd",tag:day(),stand:3}),
 d=>d.verlauf.push({id:"atelier-1",tag:"2023-02-29",stand:3}),d=>d.verlauf.push({id:"atelier-1",tag:plus(day(),1),stand:3})]){
  const d=deck();edit(d);assert.throws(()=>checked(d));
 }
});
test("Schaltjahre und Monatsgrenzen sind kalendertreu",()=>{
 assert.equal(plus("2024-02-28",1),"2024-02-29");assert.equal(plus("2026-12-30",3),"2027-01-02");
});
test("Übungen am gleichen Tag verlängern die Abstände nicht mehrfach",()=>{
 const d=deck();d.karten.length=1;
 for(const tag of ["2024-03-26","2024-03-26"])d.verlauf.push({id:"atelier-1",stand:3,tag});
 assert.equal(schedule(checked(d),"2024-03-26")[0].due,"2024-03-29");
 d.verlauf.push({id:"atelier-1",stand:3,tag:"2024-03-29"});
 assert.equal(schedule(checked(d),"2024-03-29")[0].due,"2024-04-05");
 d.verlauf.push({id:"atelier-1",stand:1,tag:"2024-04-05"});
 assert.equal(schedule(checked(d),"2024-04-05")[0].due,"2024-04-06");
});
test("Fällige offene Fragen haben am selben Datum Vorrang",()=>{
 const d=deck();d.verlauf.push({id:"atelier-4",stand:0,tag:"2024-01-01"});
 assert.equal(schedule(checked(d),"2024-01-02")[0].card.id,"atelier-4");
});
test("Browser und Python liefern denselben Plan samt IDs und Fälligkeit",()=>{
 const {spawnSync}=require("node:child_process");
 const folder=fs.mkdtempSync(path.join(require("node:os").tmpdir(),"spurkauz-test-"));
 const input=path.join(folder,"kartei.json");
 try{
  const d=deck();
  for(let i=0;i<24;i++)d.verlauf.push({id:"atelier-"+(i%6+1),tag:plus("2023-03-01",i*4),stand:i%4});
  fs.writeFileSync(input, JSON.stringify(d));
  const result=spawnSync(process.env.PYTHON||"python3",["-B",path.join(__dirname,"../plugins/pruefgespraech/skills/pruefgespraech/scripts/lernplan.py"),input],{encoding:"utf8"});
  assert.equal(result.status,0,result.stderr);
  assert.deepEqual(JSON.parse(result.stdout).map(r=>[r.id,r.faellig]),schedule(checked(d)).map(r=>[r.card.id,r.due]));
 }finally{
  if(fs.existsSync(input))fs.unlinkSync(input);
  fs.rmdirSync(folder);
 }
});
