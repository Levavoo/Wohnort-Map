import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

// Run the same classic scripts as the offline page without a browser dependency.
function setup(){
  const nodes = {}
  const document = {
    querySelector: key => nodes[key] ??= {querySelector:child=>document.querySelector(key+' '+child)},
    querySelectorAll: () => []
  }
  const source = ['rechner','ui'].map(name =>
    readFileSync(new URL('../public/finanzierung/'+name+'.js', import.meta.url),'utf8')
  ).join('\n')
  return runInNewContext(source+'\n;({read,calculate,schedule,payment,show,render,data,entries,$})',
    {document, location:{protocol:'file:'}})
}

test('all input controls render once across five steps',()=>{
  const {show,entries,$}=setup()
  let html=''
  for(let i=0;i<5;i++){
    show(i)
    html+=$('#fields').innerHTML
  }
  for(const [key] of entries) assert.equal(html.split('id="'+key+'"').length,2)
  assert.match($('#report').innerHTML,/Beispielrechnung/)
})
test('German numbers, invalid reserve and invalid loan split',()=>{
  const {data,read,render,calculate,$}=setup()
  data.price='370.000,50'
  assert.equal(read().price,370000.5)
  data.reserve='90000'
  render()
  assert.match($('#report p').textContent,/Notreserve höher/)
  data.reserve='0'
  assert.throws(()=>calculate({...read(),support:500000}),/übersteigen/)
  assert.throws(()=>calculate({...read(),bgrace:300}),/kürzer/)
})
test('purchase costs, reserves and household thresholds',()=>{
  const {calculate,read}=setup()
  const x=read()
  const r=calculate(x)
  assert.equal(r.fees,22800)
  assert.equal(r.total,332800)
  assert.equal(r.debt,278800)
  assert.equal(r.status,'Knapp')
  assert.equal(calculate({...x,net:1}).status,'Kritisch')
  assert.equal(calculate({...x,cash:150000}).status,'Solide')
  assert.ok(r.stressed<r.rest)
  assert.equal(calculate({...x,cash:500000}).rate,0)
})
test('interest only period, zero interest and early repayment across loans',()=>{
  const {calculate,read,payment,schedule}=setup()
  assert.equal(payment(12000,0,12),1000)
  const r=calculate({...read(),support:45000,sgrace:12,additional:12000,arate:0,bextra:100})
  const plan=schedule(r.loans)
  assert.equal(plan.at(-1).left,0)
  assert.ok(Math.abs(plan.reduce((n,p)=>n+p.paid-p.interest,0)-r.debt)<0.01)
  assert.equal(schedule([r.loans[1]])[0].left,45000)
  assert.ok(schedule([r.loans[0]]).length<25)
})
