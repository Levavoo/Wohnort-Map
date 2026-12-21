<template>
  <section class="rounded-xl border bg-white p-5">
    <h2 class="text-lg font-semibold">Zu Fuß ab einem Kartenpunkt</h2>
    <p v-if="!area">Für diesen Ort liegt kein geprüftes Pilotnetz vor.</p>
    <template v-else>
      <p>Wähle einen Startpunkt auf einem Weg. Der markierte Netzknoten ist der Ausgangspunkt der Rechnung.</p>
      <label>Ziel <select v-model="kind"><option value="school">Grundschulgelände</option><option value="stop">Bushaltestelle</option><option value="campus">Hochschulgelände</option></select></label>
      <div v-if="data">
        <svg ref="map" :viewBox="'0 0 '+data.size.join(' ')" aria-label="Fußwegenetz im Pilotausschnitt" @click="choose">
          <path :d="network" fill="none" stroke="#a8b4b8" stroke-width="4" />
          <polyline :points="line" fill="none" stroke="#00796b" stroke-width="9"/>
          <circle v-if="start !== null" :cx="data.nodes[start][0]" :cy="data.nodes[start][1]" r="13" fill="#192c40"/>
        </svg>
        <button class="underline" @click="example">Beispielstart auf dem Wegenetz</button>
        <div><label>Ideal bis <input v-model.number="ideal" type="number" min="0" /> min</label>
        <label>Pflichtgrenze bis <input v-model.number="limit" type="number" min="0" /> min</label></div>
        <p aria-live="polite" v-if="route && minutes !== null"><b>{{ data.names[route[1]] }}</b> · {{ minutes }} min · {{ route[0] }} m.
          {{ feedback(limit, 'Pflichtgrenze') }} {{ feedback(ideal, 'Ideal') }}</p>
        <p v-else aria-live="polite">{{ start === null ? 'Startpunkt auf dem Netz wählen.' : 'Kein angebundenes Ziel im Ausschnitt. Bewertung offen.' }}</p>
      </div>
      <p v-else>{{ error ? 'Pilotnetz konnte nicht geladen werden.' : 'Lade Wegenetz …' }}</p>
      <small>Modell mit 4,8 km/h ohne Wartezeit. Kürzester Weg im gespeicherten Ausschnitt zum erfassten Ziel. Haltestellen können bis 15 m vom Netzpunkt entfernt liegen. Standortprüfung für diesen Startpunkt. Gemeindeweite Gehzeiten bleiben offen.
        <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap-Mitwirkende · ODbL</a></small>
    </template>
  </section>
</template>
<script setup lang="ts">
type Kind = 'school' | 'stop' | 'campus'
type Pilot = {size:number[];names:string[];nodes:number[][];edges:number[][];routes:Record<Kind,([number,number,number]|null)[]>}
const props = defineProps<{ars:string}>()
const area = ({'06531005':'giessen','06531007':'heuchelheim'} as Record<string,string>)[props.ars]
const data = shallowRef<Pilot>(), error = ref(false), map = ref<SVGSVGElement>()
const start = ref<number|null>(null), kind = ref<Kind>('school'), ideal = ref<number|string>(10), limit = ref<number|string>(20)
onMounted(async()=>{if(area) try { data.value = await $fetch<Pilot>('/walking/'+area+'.json') } catch {error.value=true}})
const network = computed(()=>data.value?.edges.map(([a,b])=>'M'+data.value!.nodes[a].join(' ')+'L'+data.value!.nodes[b].join(' ')).join(' '))
const route = computed(()=>start.value === null ? null : data.value?.routes[kind.value][start.value])
const minutes = computed(()=>route.value ? Math.ceil(route.value[0]/80) : null)
function feedback(value:number|string,label:string){
  return typeof value === 'number' && value >= 0 ? label+(minutes.value! <= value ? ' erfüllt.' : ' überschritten.') : ''
}
const line = computed(()=>{
  const d=data.value, points:string[]=[]
  if(!d || start.value === null) return ''
  let n=start.value
  while(n>=0 && points.length<d.nodes.length){points.push(d.nodes[n].join(','));n=d.routes[kind.value][n]?.[2] ?? -1}
  return points.join(' ')
})
function example(){
  const nodes=data.value?.routes[kind.value]
  const i=nodes?.findIndex(r=>r && r[0]>250 && r[0]<800) ?? -1
  start.value=i>=0?i:0
}
function choose(event:MouseEvent){
  const matrix=map.value?.getScreenCTM(),d=data.value
  if(!matrix || !d) return
  const p=new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse())
  let best=25;start.value=null
  d.nodes.forEach(([x,y],i)=>{const distance=Math.hypot(x-p.x,y-p.y);if(distance<=best){best=distance;start.value=i}})
}
</script>
<style scoped>
svg{width:100%;height:280px;background:#f3f5f4;cursor:crosshair;margin:.5rem 0}label{display:inline-block;margin:.4rem .7rem .4rem 0}input,select{border:1px solid #9faab0;padding:.25rem}input{width:4rem}small{display:block;color:#475569;margin-top:.5rem}
</style>
