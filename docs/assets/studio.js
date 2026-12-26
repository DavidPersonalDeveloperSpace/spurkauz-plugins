"use strict";

// Offsets refer to the LF-normalised textarea, including leading blank lines.
function scanSrt(text, limit, readability = true) {
  const blocks = [], issues = [];
  const invalid = error => ({blocks, issues, error});
  if (limit !== null && (!Number.isSafeInteger(limit) || limit < 1))
    return invalid("Bitte eine positive ganze Laufzeit angeben.");
  if (text.length > 100000) return invalid("Bitte höchstens 100.000 Zeichen auf einmal prüfen.");
  const source = text.replace(/\r\n?/g, "\n");
  if (!source.trim()) return invalid("Der Untertiteltext fehlt.");
  if (source.includes("\0")) return invalid("Der Text enthält ein ungültiges Nullzeichen. Bitte als UTF-8 einfügen.");
  const stamp = "(\\d{2,3}):([0-5]\\d):([0-5]\\d),(\\d{3})";
  const pair = new RegExp("^" + stamp + "[ \\t]+-->[ \\t]+" + stamp + "$");
  const millis = (m, i) => (+m[i]*3600 + +m[i+1]*60 + +m[i+2])*1000 + +m[i+3];
  let prev = 0, prior = null, offset = source.length - source.trimStart().length;
  const body = source.trim();
  const separator = /\n[ \t]*\n(?:[ \t]*\n)*/g;
  let from = 0;
  while (from < body.length) {
    const gap = separator.exec(body);
    const part = body.slice(from, gap ? gap.index : body.length);
    const lines = part.split("\n");
    const start = offset + from;
    from = gap ? separator.lastIndex : body.length;
    const block = {index:blocks.length, start, end:start + part.length, lines, prior, prev};
    blocks.push(block);
    const flag = (kind, message) => issues.push({index:block.index, kind, message});
    if (lines[0].trim() !== String(block.index+1)) flag("number","Nummerierung prüfen.");
    const m = (lines[1] || "").trim().match(pair);
    if (!m) {
      flag("stamp","Zeitangabe fehlt oder ist ungültig.");
      continue;
    }
    const a = millis(m,1), b = millis(m,5);
    const visible = lines.slice(2)
      .map(l => l.replace(/<\/?(?:i|b|u|font)(?:\s+[^>]*)?>/gi,"").trim().normalize("NFC"))
      .filter(Boolean);
    const count = [...visible.join(" ")].length;
    Object.assign(block, {a, b, count, visible});
    if (!visible.length) flag("empty","Text fehlt.");
    if (lines.slice(2).some(x => x.includes("-->"))) flag("gap","Vor der nächsten Zeitangabe fehlt eventuell eine Leerzeile.");
    if (a >= b) flag("order","Ende liegt nicht nach dem Start.");
    if (a < prev) {
      if (a < blocks[prior].a || b <= a) flag("sequence","Falsche Reihenfolge der Zeitangaben.");
      else flag("overlap","Überschneidung mit Block " + (prior+1) + " (" + (Math.min(prev,b)-a) + " ms).");
    }
    if (limit !== null && b > limit) flag("late","Endet " + (b-limit) + " ms nach dem Video.");
    if (readability) {
      if (visible.length>2) flag("rows",visible.length+" Zeilen. Auf zwei Zeilen kürzen oder teilen.");
      const max = visible.reduce((n,l) => Math.max(n,[...l].length), 0);
      if (max>36) flag("long","Längste Zeile hat "+max+" Zeichen. Ziel höchstens 36.");
      if (b>a && count*1000>17*(b-a)) {
        const rate = count*1000/(b-a);
        const speed = rate<17.05 ? "Knapp über 17" : rate.toFixed(1).replace(".",",");
        flag("fast",speed+" Zeichen/s. Text kürzen oder länger zeigen (Ziel 17).");
      }
    }
    if (b>a && b>prev) {prev=b; prior=block.index}
  }
  return {blocks, issues, limit, source, error:null};
}

function issueText(issue) {
  return "Block " + (issue.index+1) + " – " + issue.message;
}

function checkTimes(text, limit, readability=false) {
  const report = scanSrt(text, limit, readability);
  return report.error ? [report.error] : report.issues.map(issueText);
}

function init() {
  const $ = id => document.getElementById(id);
  document.querySelectorAll("[data-open]").forEach(b => {
    b.onclick = () => $(b.dataset.open).showModal();
  });
  const uses = {
    fallprobe:"Erstelle mit $fallprobe einen eigenen Fall für vier Personen. Prüfe, ob jede Spur wichtig ist.",
    schnittkontrolle:"Prüfe mit $schnittkontrolle die Beispieluntertitel und erkläre mir beide Fehler.",
    pruefgespraech:"Starte mit $pruefgespraech die Übung im Atelier Nord. Stelle immer nur eine Frage."
  };
  const hosted = location.protocol === "https:" || location.protocol === "http:";
  const catalog = hosted ? "DavidPersonalDeveloperSpace/spurkauz-plugins" : ".";
  if (hosted) $("setup").textContent = "Füge den Spurkauz-Katalog mit einer kompatiblen Codex-CLI einmal hinzu. Wähle dein Plugin und führe die Befehle im Terminal aus. Wenn du den Katalog schon hast, genügt die zweite Zeile.";
  $("plugin").onchange = () => {
    const name=$("plugin").value;
    $("cmd").textContent="codex plugin marketplace add "+catalog+"\ncodex plugin add "+name+"@spurkauz";
    $("copy").textContent="Befehle kopieren";
    $("use").textContent="„"+uses[name]+"“";
  };
  $("plugin").onchange();
  $("copy").onclick = async () => {
    try {
      await navigator.clipboard.writeText($("cmd").textContent);
      $("copy").textContent="Kopiert";
    } catch {
      const selection=window.getSelection();
      selection.selectAllChildren($("cmd"));
      $("copy").textContent="Text markiert. Jetzt manuell kopieren.";
    }
  };
  const sample=$("subtitles").defaultValue;
  const clear=()=>{$("feedback").textContent=""};
  const duration=$("duration");
  let demoLength=true;
  duration.oninput=()=>{demoLength=false;clear()};
  $("subtitles").oninput=()=>{
    if(demoLength && $("subtitles").value!==sample){duration.value="";demoLength=false}
    clear();
  };
  $("readability").onchange=clear;
  $("check").onclick=()=>{
    const limit=duration.value==="" && !duration.validity.badInput ? null : duration.valueAsNumber;
    const issues=checkTimes($("subtitles").value,limit,$("readability").checked);
    $("feedback").classList.toggle("bad",issues.length>0);
    $("feedback").textContent=(issues.join("\n")||"Die Zeitangaben passen. Prüfe beim Abspielen noch Wortlaut und Synchronität.")
      +(limit===null?"\nKein Vergleich mit dem Videoende.":"");
    $("feedback").scrollIntoView({block:"nearest"});
  };
  const corrected=sample.replace("01,200","01,400").replace("05,600","05,000");
  let saved=null;
  $("reset").onclick=()=>{
    if(![sample,corrected].includes($("subtitles").value)||$("duration").value!=="5000"){
      saved=[$("subtitles").value,$("duration").value];$("recall").hidden=false;
    }
    $("subtitles").value=sample;duration.value=5000;demoLength=true;clear();
  };
  $("recall").onclick=()=>{if(saved){[$("subtitles").value,duration.value]=saved;demoLength=false;$("recall").hidden=true;clear()}};
  $("correct").onclick=()=>{
    $("reset").click();
    $("subtitles").value=corrected;
    $("check").click();
  };
  const cards=[
    ["Sam ist Mitglied. Der Bremsentest ist im Buch bestätigt. Die offizielle Ausstellung steht im Plan. Darf Sam ohne Zustimmung der Leitung fünf Stunden fahren?",
     "Ja. Nach Regel 1 ersetzt der Eintrag für die Ausstellung die Zustimmung zur längeren Fahrt. Die Pflicht aus Regel 2 ist ebenfalls erfüllt.","Ausnahme zur Zeitgrenze"],
    ["Um 19:50 Uhr ist die rote Box defekt. Lea schreibt dem Abenddienst und nimmt den Schlüssel mit nach Hause. Genügt das?",
     "Nein. Laut Regel 3 muss der Abenddienst den Schlüssel entgegennehmen und die Uhrzeit vermerken. Die Nachricht reicht nicht.","Schlüsselübergabe"],
    ["Sam plant dieselbe Fahrt wie am Anfang. Diesmal wurde der Bremsentest gemacht, im Buch steht aber nichts. Darf Sam losfahren?",
     "Noch nicht. Regel 2 verlangt die Bestätigung im Buch. Die Ausnahme in Regel 1 betrifft nur die Zustimmung. Der fehlende Eintrag ist entscheidend.","Bestätigung des Bremsentests"]
  ];
  let index=0, review=[];
  function render(){
    const done=index===cards.length;
    $("count").textContent=done?"Auswertung":"Selbsttest  /  Frage "+(index+1)+" von "+cards.length;
    $("solution").hidden=true;
    $("score").hidden=!done;
    for(const k of ["question","answer","show","rules"])$(k).hidden=done;
    $("answer").value="";
    if(done){
      $("details").textContent=(cards.length-review.length)+" von 3 laut Selbsteinschätzung selbst gelöst.\n"+
       (review.length?"Wiederholen solltest du diese Punkte.\n• "+review.join("\n• "):"Ändere beim nächsten Versuch eine Bedingung pro Fall.");
    } else {
      $("question").textContent=cards[index][0];
    }
    $("exam").scrollTop=0;
  }
  $("show").onclick=()=>{
    $("reason").textContent=cards[index][1];
    $("solution").hidden=false;
    $("show").hidden=true;
    $("understood").focus();
  };
  $("understood").onclick=()=>{index++;render()};
  $("repeat").onclick=()=>{review.push(cards[index][2]);index++;render()};
  $("start").onclick=()=>{index=0;review=[];render()};
  render();
}
if (typeof document !== "undefined") init();
if (typeof module !== "undefined") module.exports={checkTimes, scanSrt, issueText};
