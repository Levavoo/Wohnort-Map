'use strict'
const taxes = {
  'Baden-Württemberg':5, Bayern:3.5, Berlin:6, Brandenburg:6.5, Bremen:5.5,
  Hamburg:5.5, Hessen:6, 'Mecklenburg-Vorpommern':6, Niedersachsen:5,
  'Nordrhein-Westfalen':6.5, 'Rheinland-Pfalz':5, Saarland:6.5,
  Sachsen:5.5, 'Sachsen-Anhalt':5, 'Schleswig-Holstein':6.5, Thüringen:5
}

function payment(amount, percent, months) {
  const i = percent / 1200
  return i ? amount * i / -Math.expm1(-months * Math.log1p(i)) : amount / months
}

// Full repayment at a fixed nominal rate, including interest-only months.
function calculate(x) {
  const income = x.net + x.second + x.other
  const upkeep = x.area * x.upkeep / 12
  const living = x.daily + x.travel + x.fixed + x.misc + x.utilities + x.property + x.insurance + x.condo + upkeep
  const tax = (x.price - x.inventory) * taxes[x.state] / 100
  const fees = tax + x.price * (x.notary + x.broker) / 100
  const extras = x.repairs + x.move + x.once + x.contingency
  const total = x.price + fees + extras
  const available = x.cash - x.reserve
  const debt = Math.max(0, total - available - x.grant)
  const bank = debt - x.support - x.additional
  if (bank < -1e-7) throw Error('Die weiteren Kredite übersteigen den Bedarf. Bitte unter „Kredite“ reduzieren.')
  const loans = [['b',Math.max(0,bank)],['s',x.support],['a',x.additional]]
    .filter(([,amount])=>amount>1e-7).map(([id,amount])=>{
      const months = x[id+'years'] * 12 - x[id+'grace']
      if (months <= 0) throw Error('Die tilgungsfreie Zeit muss kürzer als die Laufzeit sein.')
      const rate = shock => payment(amount,x[id+'rate']+shock,months) + x[id+'extra']
      return {amount,rate:rate(0),stress:rate(x.shock),interest:x[id+'rate']/1200,grace:x[id+'grace'],months}
    })
  const sum = key => loans.reduce((n,l)=>n+l[key],0)
  const rate = sum('rate'), stress = sum('stress')
  const rest = income-living-rate, stressed = income-living-stress
  const ratio = rate/income*100, leverage = debt/(x.value || x.price)*100
  const reserve = x.reserve/(living+rate)
  const checks = [rest>=x.buffer,ratio<=x.limit,reserve>=x.minimum,available>=fees,leverage<=x.max]
  const close = rest>=0 && ratio<=x.limit+5 && reserve>=1 && leverage<=Math.max(110,x.max+20)
  const status = checks.every(Boolean)?'Solide':close?'Knapp':'Kritisch'
  const stressStatus = stressed>=x.buffer && stress/income*100<=x.limit?'Solide':stressed>=0?'Knapp':'Kritisch'
  const capacity = Math.max(0,Math.min(income*x.limit/100,income-living-x.buffer))
  return {income,living,upkeep,tax,fees,extras,total,available,debt,bank,rate,stress,rest,stressed,
    ratio,leverage,reserve,checks,status,stressStatus,capacity,loans}
}

function schedule(loans) {
  const balances = loans.map(l=>l.amount)
  const rows = []
  let interest=0, paid=0
  for(let m=1; balances.some(b=>b>1e-7); m++){
    loans.forEach((l,i)=>{
      const cost = balances[i]*l.interest
      const principal = m<=l.grace ? 0 : m>=l.months+l.grace ? balances[i] : Math.min(balances[i],l.rate-cost)
      balances[i]-=principal
      interest+=cost
      paid+=cost+principal
    })
    const left=balances.reduce((a,b)=>a+b,0)
    if(m%12===0 || left<1e-7){
      rows.push({m,interest,paid,left})
      interest=paid=0
    }
  }
  return rows
}
