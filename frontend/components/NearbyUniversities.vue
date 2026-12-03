<template>
  <section class="space-y-3 rounded-xl border bg-white p-5">
    <h2 class="text-lg font-semibold">Hochschulen im Umkreis</h2>
    <p class="text-xs text-slate-600">Luftlinie ab Gemeindemittelpunkt zum Hochschulort (GeoNames, CC BY). Campus und Fahrzeit können abweichen. Auch Fernhochschulen sind enthalten.</p>
    <div class="flex flex-wrap gap-3 text-sm">
      <label>Radius <select v-model.number="radius" class="rounded border p-2"><option v-for="n in [15,30,50,100,200,1000]" :key="n" :value="n">{{ n === 1000 ? 'Deutschland' : n + ' km' }}</option></select></label>
      <label>Fach <select v-model="field" class="rounded border p-2"><option value="">Alle</option><option v-for="f in fields" :key="f">{{ f }}</option></select></label>
      <label>Sortierung <select v-model="byRank" class="rounded border p-2"><option :value="false">Entfernung</option><option :value="true">DFG-Rang</option></select></label>
    </div>
    <p v-if="error" role="alert">Hochschuldaten konnten nicht geladen werden.</p>
    <template v-else-if="data">
      <p class="text-sm">{{ nearby.length }} Einträge im Verzeichnis</p>
      <UniversityList :sites="nearby.slice(0, limit)" :ranks="data.ranks" />
      <button v-if="nearby.length > limit" type="button" class="text-sm underline" @click="limit += 10">Weitere anzeigen</button>
    </template>
    <p v-else>Hochschulen werden geladen …</p>
  </section>
</template>
<script setup lang="ts">
import { fields, kilometres, type Directory, type Site } from '~/utils/universities'
const props = defineProps<{ lat: number; lon: number }>()
const { apiFetch } = useApi()
const { data, error } = useAsyncData('university-directory', () => apiFetch<Directory>('/universities'), { server: false })
const radius = ref(30), field = ref(''), byRank = ref(false), limit = ref(6)
watch([radius, field, byRank, () => props.lat, () => props.lon], () => { limit.value = 6 })
const rank = (s: Site) => s.dfg ? data.value!.ranks[s.dfg][0].rank : 999
const nearby = computed(() => (data.value?.sites || [])
  .filter(s => !field.value || s.fields.includes(field.value))
  .map(s => ({ ...s, km: kilometres(props.lat, props.lon, s) }))
  .filter(s => s.km <= radius.value)
  .sort((a,b) => (byRank.value ? rank(a) - rank(b) : 0) || a.km - b.km || b.students - a.students))
</script>
