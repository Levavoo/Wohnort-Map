'use strict'
const $ = s=>document.querySelector(s)
const fmt = n=>n.toLocaleString('de-DE',{maximumFractionDigits:2})
const eur = n=>fmt(n)+' €'
const pct = n=>fmt(n)+' %'
const loan = (id,rate)=>[
  [id+'rate','Sollzins pro Jahr',rate,'Aus dem Kreditangebot. Für 3,5 % gib 3,5 ein.','%'],
  [id+'years','Laufzeit bis zur vollständigen Rückzahlung',25,'Wie lange zahlst du insgesamt? Die Zinsbindung kann kürzer sein.','Jahre'],
  [id+'grace','Monate mit reiner Zinszahlung',0,'Diese Monate zählen zur Laufzeit. Danach steigt die Rate.','Monate'],
  [id+'extra','Zusätzliche Tilgung pro Monat',0,'Nur eintragen, wenn der Vertrag das erlaubt.']
]
const pages = [
 ['Kauf','Was kostet die Immobilie?', 'Nimm das Exposé zur Hand. Unter „Weitere Kosten“ findest du auch die geschätzten Gebühren.',
 ['price','Kaufpreis',285000,'Ohne Gebühren und Umbau.'],
 ['state','Bundesland','Hessen','Der Ort der Immobilie bestimmt die Grunderwerbsteuer.'],
 ['area','Wohnfläche',105,'Damit berechnen wir die monatliche Rücklage für Reparaturen.','m²'],
 ['repairs','Geplante Renovierung',15000,'Zum Beispiel Heizung, Bad oder neue Fenster.'],
 ['Weitere Kosten und Immobilienwert',
 ['notary','Notar und Grundbuch',2,'Geschätzter Anteil am Kaufpreis.','%'],
 ['broker','Dein Anteil an der Maklerprovision',0,'Ohne Makler bei 0 lassen.','%'],
 ['move','Umzug und Einrichtung',4000],['once','Weitere einmalige Ausgaben',0],
 ['contingency','Puffer für Mehrkosten',6000,'Zusätzlich eingeplantes Geld für den Kauf.'],
 ['inventory','Bewegliches Inventar im Preis',0,'Nur steuerlich anerkanntes, separat ausgewiesenes Inventar eintragen.'],
 ['value','Geschätzter Marktwert',0,'Bei 0 rechnen wir mit dem Kaufpreis. Die Bank kann anders bewerten.']]],
 ['Geld','Was steht dir zur Verfügung?', 'Trage das Geld ein, das tatsächlich auf deinem Konto ankommt.',
 ['net','Monatliches Netto',3300,'Nach Steuern und Sozialabgaben.'],
 ['second','Zweites Netto pro Monat',1900,'Bei einem Einkommen 0 eintragen.'],
 ['cash','Verfügbare Ersparnisse',70000,'Inklusive des Geldes, das du zurücklegen möchtest.'],
 ['reserve','Davon als Notreserve behalten',16000,'Dieser Teil bleibt nach dem Kauf auf deinem Konto.'],
 ['Weitere Einnahmen und Zuschüsse',['other','Weitere sichere Einnahmen pro Monat',0],
 ['grant','Bestätigte Zuschüsse',0,'Einmalig verfügbar und ohne Rückzahlung. Förderkredite gehören unter „Kredite“.']]],
 ['Alltag','Was gibst du nach dem Kauf aus?', 'Alles pro Monat, ohne bisherige Miete und ohne neue Kreditrate. Teile jährliche Rechnungen durch zwölf.',
 ['daily','Lebenshaltung',950,'Lebensmittel, Kleidung, Haushalt, Freizeit und Urlaub.'],
 ['travel','Mobilität',300,'Auto, Kraftstoff, Wartung und Fahrkarten.'],
 ['fixed','Weitere feste Ausgaben',420,'Abos, Kinderbetreuung, Versicherungen und bestehende Kredite.'],
 ['utilities','Laufende Wohnkosten',340,'Strom, Heizung, Wasser und Müll.'],
 ['Hauskosten und Rücklagen',['property','Grundsteuer',40],['insurance','Gebäudeversicherung',45],
 ['condo','Zusätzliches Hausgeld',0,'Nur Beträge, die oben noch fehlen.'],
 ['upkeep','Reparaturen pro Quadratmeter im Jahr',18,'Für ältere Häuser ggf. erhöhen.','€/m²'],
 ['misc','Sonstiges und unregelmäßige Ausgaben',150]]],
 ['Kredite','Wie möchtest du finanzieren?', 'Die Hausbank übernimmt automatisch den offenen Betrag. Wir rechnen mit gleichbleibendem Zinssatz bis zur Rückzahlung.',
 ...loan('b',3.5).slice(0,2),
 ['Weitere Optionen der Hausbank',...loan('b',3.5).slice(2)],
 ['Förderdarlehen',['support','Kreditbetrag',0,'Zum Beispiel ein zugesagter KfW-Kredit.'],...loan('s',2)],
 ['Zusätzlicher Kredit',['additional','Kreditbetrag',0],...loan('a',4)]],
 ['Ziele','Was gibt dir Sicherheit?', 'Die Startwerte stammen aus der Vorlage. Passe sie an deinen Haushalt an. Banken verwenden eigene Kriterien.',
 ['buffer','Gewünschter Rest pro Monat',500,'So viel soll nach allen Ausgaben frei bleiben.'],
 ['limit','Höchster Anteil der Rate am Netto',35,'Bei 35 % gehen von 100 € Einkommen höchstens 35 € an die Kreditgeber.','%'],
 ['minimum','Notreserve für alle Ausgaben',3,'Wie lange soll dein Geld ohne Einkommen reichen?','Monate'],
 ['max','Kredit im Verhältnis zum Immobilienwert',90,'Bei 90 % sind das 90.000 € Kredit je 100.000 € Immobilienwert.','%'],
 ['shock','Zinsanstieg im Test',2,'Aus 3 % werden bei einem Anstieg um 2 Punkte 5 %.','Prozentpunkte']]
]
const entries = pages.flatMap(p=>p.slice(3).flatMap(f=>Array.isArray(f[1])?f.slice(1):[f]))
const defaults = Object.fromEntries(entries.map(([id,,v])=>[id,String(v).replace('.',',')]))
let data={...defaults}, step=0
function field(spec){
  const [id,label,v,hint='',unit='€']=spec
  if(Array.isArray(label)) return '<details><summary>'+id+'</summary>'+spec.slice(1).map(field).join('')+'</details>'
  const control=id==='state'?'<select id="state">'+Object.keys(taxes).map(s=>'<option>'+s+'</option>').join('')+'</select>':
    '<span class="input"><input id="'+id+'" inputmode="decimal" autocomplete="off"><span>'+unit+'</span></span>'
  return '<label>'+label+control+'<small>'+hint+'</small></label>'
}
function show(index){
  step=index
  const [,title,desc,...fields]=pages[step]
  $('nav').innerHTML=pages.map(([name],i)=>'<button data-index="'+i+'" '+(step===i?'aria-current="step"':'')+'>'+name+'</button>').join('')
  $('#fields').innerHTML='<h2>'+title+'</h2><p>'+desc+'</p>'+fields.map(field).join('')
  document.querySelectorAll('input,select').forEach(el=>el.value=data[el.id])
  $('#prev').disabled=!step
  $('#next').textContent=step===4?'Zum Ergebnis ↓':'Weiter zu '+pages[step+1][0]+' →'
  render()
}
function read(){
  const x={state:data.state}
  for(const [id,label,,,unit] of entries){
    if(id==='state')continue
    const raw=data[id].trim()
    const n=Number(raw.replace(/^(\d{1,3}(?:\.\d{3})+)(?=,|$)/,s=>s.replaceAll('.','')).replace(',','.'))
    const whole=['Jahre','Monate'].includes(unit)
    const max=unit==='Jahre'?100:unit==='%'?200:unit==='Prozentpunkte'?100:1e10
    if(!/^(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d+)?$|^\d+\.\d{1,2}$/.test(raw)||!Number.isFinite(n)||n>max||(whole&&!Number.isInteger(n))||((id==='price'||id==='area'||unit==='Jahre')&&!n))
      throw Error('„'+label+'“ prüfen. '+(whole?'Ganze Zahl':'Betrag oder Zahl')+' bis '+fmt(max)+' eingeben. Nutze das Komma für Nachkommastellen.')
    x[id]=n
  }
  if(x.net+x.second+x.other<=0)throw Error('Unter „Geld“ fehlt das monatliche Einkommen.')
  if(x.reserve>x.cash)throw Error('Unter „Geld“ ist die Notreserve höher als die Ersparnisse.')
  if(x.inventory>x.price)throw Error('Das Inventar darf den Kaufpreis nicht übersteigen.')
  if(!['daily','fixed','travel','utilities','property','insurance','condo','misc','upkeep'].some(k=>x[k]>0))
    throw Error('Bitte gib unter „Alltag“ deine monatlichen Kosten an.')
  return x
}
const row=(label,val)=>'<div class="row"><span>'+label+'</span><b>'+val+'</b></div>'
function render(){
  const report=$('#report')
  report.className='panel'
  let x,r
  try{x=read();r=calculate(x)}catch(e){
    report.innerHTML='<div class="content"><h2>Eingaben prüfen</h2><p></p></div>'
    report.querySelector('p').textContent=e.message
    return
  }
  const demo=entries.every(([id])=>data[id]===defaults[id])
  const parts=[['Alltag und Wohnen',r.living,'#8faad0'],['Kreditrate',r.rate,'#3985ef'],['Übrig',Math.max(0,r.rest),'#16ab91']]
  const checks=[
    ['Monatlicher Rest',eur(r.rest),'mind. '+eur(x.buffer)],
    ['Rate vom Netto',pct(r.ratio),'max. '+pct(x.limit)],
    ['Notreserve',fmt(r.reserve)+' Monate','mind. '+x.minimum+' Monate'],
    ['Eigenkapital für Nebenkosten',eur(r.available),'mind. '+eur(r.fees)],
    ['Kredit zum Immobilienwert',pct(r.leverage),'max. '+pct(x.max)]
  ]
  const tips=[
    'Für deinen Wunschpuffer fehlen monatlich '+eur(x.buffer-r.rest)+'.',
    'Die Rate liegt '+eur(r.rate-r.income*x.limit/100)+' über deinem Monatslimit.',
    'Für die gewünschte Reserve fehlen '+eur(x.minimum*(r.living+r.rate)-x.reserve)+'.',
    'Für die Kaufgebühren fehlen '+eur(r.fees-r.available)+' aus eigenen Mitteln.',
    'Der Kredit liegt '+eur(r.debt-(x.value||x.price)*x.max/100)+' über deinem Ziel für den Immobilienwert.'
  ]
  const plan=schedule(r.loans)
  report.innerHTML=`
    <div class="hero"><div class="top">${demo?'Beispielrechnung':'Dein Finanzierungscheck'} <span class="badge ${r.status}">${r.status}</span></div>
    <small style="color:#d7e7fb">Bitte prüfe alle fünf Schritte. Unveränderte Felder enthalten Beispielwerte.</small>
    <div class="amount">${eur(r.rest)}</div><p>${r.rest<0?'Fehlbetrag':'Übrig'} pro Monat nach allen Kosten und Kreditraten</p>
    <div class="bar" aria-hidden="true">${parts.map(([,v,c])=>v?'<i style="flex:'+v+';background:'+c+'"></i>':'').join('')}</div>
    ${row('Nettoeinkommen',eur(r.income))}
    ${parts.slice(0,2).map(([name,v,c])=>row('<i class="dot" style="background:'+c+'"></i>'+name,eur(v))).join('')}
    </div>
    <div class="content">
    ${row('Gesamtkosten',eur(r.total))}${row('Benötigter Kredit',eur(r.debt))}
    <h2>${r.checks.filter(Boolean).length} von 5 Zielen erreicht</h2>
    <p>${tips[r.checks.indexOf(false)]||'Alle fünf Ziele sind bei den eingegebenen Konditionen erfüllt.'}</p>
    ${checks.map(([name,v,target],i)=>'<div class="row check"><span>'+name+'<small>'+target+'</small></span><b class="'+(r.checks[i]?'good':'fail')+'">'+(r.checks[i]?'✓ ':'✕ ')+v+'</b></div>').join('')}
    <div class="stress"><b>Was passiert bei +${fmt(x.shock)} Prozentpunkten?</b>
    ${row('Neue Monatsrate',eur(r.stress))}${row('Monatlicher Rest',eur(r.stressed))}
    <small>Monatsbudget: ${r.stressStatus}. Test mit höherem Zins ab dem ersten Tag für alle Kredite. Keine Prognose für die Anschlussfinanzierung.</small></div>
    <details><summary>Wie setzt sich der Kredit zusammen?</summary>
    ${row('Kaufpreis',eur(x.price))}${row('Grunderwerbsteuer · '+pct(taxes[x.state]),eur(r.tax))}
    ${row('Notar und Grundbuch',eur(x.price*x.notary/100))}${row('Makler',eur(x.price*x.broker/100))}
    ${row('Renovierung, Umzug, Extras und Puffer',eur(r.extras))}
    ${row('Einsetzbare Ersparnisse',eur(r.available))}${row('Zuschüsse',eur(x.grant))}
    ${row('Hausbank',eur(Math.max(0,r.bank)))}${row('Weitere Kredite inkl. Förderung',eur(x.support+x.additional))}
    </details>
    <details><summary>Monatsbudget und Tilgungsplan</summary>
    ${row('Reparaturrücklage im Alltag',eur(r.upkeep))}
    ${row('Ratenlimit nach Puffer und Nettoziel',eur(r.capacity))}
    <p>Die Auswertung addiert alle Raten nach der tilgungsfreien Zeit. Der Plan berücksichtigt reine Zinszahlungen und zusätzliche Tilgung. Beträge in Euro je Kreditjahr.</p>
    ${plan.length?'<table><tr><th>Jahr</th><th>Gezahlt</th><th>Zinsen</th><th>Restschuld</th></tr>'+plan.map((p,i)=>'<tr><td>'+(i+1)+'</td>'+[p.paid,p.interest,p.left].map(v=>'<td>'+fmt(Math.round(v))+'</td>').join('')+'</tr>').join('')+'</table>':'Kein Kredit nötig.'}
    ${row('Zinsen insgesamt',eur(plan.reduce((n,p)=>n+p.interest,0)))}</details>
    <details><summary>Was bedeutet das Ergebnis?</summary>
    <p>Solide bedeutet, dass alle fünf Ziele erfüllt sind. Knapp bedeutet, dass du mindestens ein Ziel verfehlst, aber kein Monatsminus hast, mindestens einen Monat Reserve behältst und höchstens fünf Prozentpunkte über deiner Ratenquote liegst. Der Kredit darf dabei höchstens ${pct(Math.max(110,x.max+20))} des Immobilienwerts betragen. Sonst gilt die Rechnung als kritisch.</p>
    <p>Der Zinstest bewertet nur Restbetrag und Ratenquote. Ein Minus ist kritisch. Prüfe vor einer Entscheidung alle Beispielwerte, auch in den aufklappbaren Bereichen.</p></details>
    </div>`
}
if(location.protocol==='file:') $('#back').hidden=true
$('#fields').oninput=e=>{data[e.target.id]=e.target.value;render()}
$('nav').onclick=e=>{if(e.target.matches('button'))show(+e.target.dataset.index)}
$('#next').onclick=()=>{
  if(step===4) return $('#report').focus()
  show(step+1)
  $('nav').scrollIntoView({block:'start'})
}
$('#prev').onclick=()=>{show(step-1);$('nav').scrollIntoView()}
$('#reset').onclick=()=>{if(confirm('Eingaben durch Beispielwerte ersetzen?')){data={...defaults};show(0)}}
show(0)
