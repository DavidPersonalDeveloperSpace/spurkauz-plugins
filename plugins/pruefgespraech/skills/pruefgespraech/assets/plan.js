"use strict";
// Lokale Kalendertage. UTC-Arithmetik verhindert Verschiebungen an Zeitumstellungen.
const labels=["offen","mit Hilfe","nach Nachfrage","selbständig"];
const fields=["thema","stelle","quelle","frage","nachfrage","loesung"];
function day(d=new Date()){
  return [String(d.getFullYear()).padStart(4,"0"),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
}
function plus(date,n){
  const t=new Date(date+"T00:00:00Z");
  t.setUTCDate(t.getUTCDate()+n);return t.toISOString().slice(0,10);
}
function checked(raw){
  const fail=reason=>{throw new Error(reason)};
  if(!raw||raw.version!==1||!Array.isArray(raw.karten)||!Array.isArray(raw.verlauf)
    ||raw.karten.length<1||raw.karten.length>300||raw.verlauf.length>20000)fail("Bitte eine Lernkartei mit 1–300 Karten und höchstens 20.000 Einträgen wählen.");
  const ids=new Set();
  const karten=raw.karten.map(c=>{
    if(!c||typeof c.id!=="string"||!/^[a-z0-9_-]{1,48}$/i.test(c.id)||ids.has(c.id))fail("Kartenkennung fehlt oder ist doppelt.");
    ids.add(c.id);
    const card={id:c.id};
    for(const k of fields){
      if(typeof c[k]!=="string"||!c[k].trim()||c[k].length>3000)fail("Ungültiges Feld in einer Karte ("+k+").");
      card[k]=c[k].trim();
    }
    return card;
  });
  let prior="";
  const verlauf=raw.verlauf.map(r=>{
    if(!r||!ids.has(r.id)||!Number.isInteger(r.stand)||r.stand<0||r.stand>3||
      typeof r.tag!=="string"||!/^20\d\d-\d\d-\d\d$/.test(r.tag)||!Number.isFinite(Date.parse(r.tag))||
      plus(r.tag,0)!==r.tag||r.tag<prior||r.tag>day())fail("Ungültiges Datum, unbekannte Karte oder ungültiger Stand.");
    prior=r.tag;return {id:r.id,tag:r.tag,stand:r.stand};
  });
  return {version:1,karten,verlauf};
}
function schedule(state,today=day()){
  const latest=new Map();
  for(const rec of state.verlauf){
    const prev=latest.get(rec.id);
    const streak=rec.stand===3?Math.min(5,(prev?.streak||0)+(prev?.tag===rec.tag&&prev?.streak?0:1)):0;
    const days=streak?[0,3,7,14,30,60][streak]:[1,1,2][rec.stand];
    latest.set(rec.id,{...rec,streak,due:plus(rec.tag,days)});
  }
  return state.karten.map((card,index)=>{
    const rec=latest.get(card.id);
    return {card,index,due:rec?.due||today,stand:rec?.stand??-1,count:rec?.streak||0,tag:rec?.tag||""};
  }).sort((a,b)=>a.due.localeCompare(b.due)||(a.stand<0?4:a.stand)-(b.stand<0?4:b.stand)||a.index-b.index);
}
if(typeof module!=="undefined")module.exports={checked,schedule,day,plus,labels};
