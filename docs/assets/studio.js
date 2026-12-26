"use strict";

function checkTimes(text, limit, readability=false) {
  if (limit !== null && (!Number.isSafeInteger(limit) || limit < 1)) return ["Bitte eine positive ganze Laufzeit angeben."];
  const body = text.replace(/\r\n?/g, "\n").trim();
  if (!body) return ["Der Untertiteltext fehlt."];
  if (text.length > 100000) return ["Bitte höchstens 100.000 Zeichen auf einmal prüfen."];
  const problems = [];
  const stamp = "(\\d{2,3}):([0-5]\\d):([0-5]\\d),(\\d{3})";
  const pair = new RegExp("^" + stamp + "[ \\t]+-->[ \\t]+" + stamp + "$");
  const time = (m, i) => (+m[i] * 3600 + +m[i+1] * 60 + +m[i+2]) * 1000 + +m[i+3];
  let prev = 0;
  body.split(/\n[ \t]*\n(?:[ \t]*\n)*/).forEach((part, i) => {
    const lines = part.split("\n");
    const start = "Block " + (i + 1) + " – ";
    if (lines[0].trim() !== String(i + 1)) problems.push(start + "Nummerierung prüfen.");
    const m = (lines[1] || "").trim().match(pair);
    if (!m) { problems.push(start+"Zeitangabe fehlt oder ist ungültig."); return; }
    const a = time(m,1), b = time(m,5);
    const visible=lines.slice(2).map(l=>l.replace(/<\/?(?:i|b|u|font)(?:\s+[^>]*)?>/gi,"").trim().normalize("NFC")).filter(Boolean);
    if (!visible.length) problems.push(start + "Text fehlt.");
    if (lines.slice(2).some(x => x.includes("-->"))) problems.push(start + "Vor der nächsten Zeitangabe fehlt eventuell eine Leerzeile.");
    if (a >= b) problems.push(start + "Ende liegt nicht nach dem Start.");
    if (a < prev) problems.push(start + "Überschneidung oder falsche Reihenfolge (" + (prev-a) + " ms).");
    if (limit !== null && b > limit) problems.push(start + "Endet " + (b-limit) + " ms nach dem Video.");
    if(readability){
      if(visible.length>2) problems.push(start+visible.length+" Zeilen. Auf zwei Zeilen kürzen oder teilen.");
      const max=Math.max(0,...visible.map(l=>[...l].length));
      if(max>36) problems.push(start+"Längste Zeile hat "+max+" Zeichen. Ziel höchstens 36.");
      const cps=[...visible.join(" ")].length*1000/(b-a);
      if(b>a&&cps>17) problems.push(start+cps.toFixed(1).replace(".",",")+" Zeichen/s. Text kürzen oder länger zeigen (Ziel 17).");
    }
    prev = Math.max(prev,b);
  });
  return problems;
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
  $("plugin").onchange = () => {
    const name=$("plugin").value;
    $("cmd").textContent="codex plugin marketplace add .\ncodex plugin add "+name+"@spurkauz";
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
if (typeof module !== "undefined") module.exports={checkTimes};
