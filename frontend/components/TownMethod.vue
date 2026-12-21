<template>
  <details v-if="town" class="rounded-xl border bg-white p-4">
    <summary class="cursor-pointer font-semibold">Messwerte und Bewertung für {{ town.name }}</summary>
    <label>Kennzahl <select v-model="key"><option v-for="k in ids" :key="k" :value="k">{{ metrics[k][0] }}</option></select></label>
    <p><b>{{ display(town[key], metrics[key][1]) }}</b> · {{ metrics[key][2] }}</p>
    <p v-if="profile.advanced && result !== null">Bei deinem Ideal von {{ profile.rules[key].ideal }} {{ metrics[key][1] }} ergibt dieser Wert {{ fmt(result) }} von 100 Punkten. Einzelgewicht {{ profile.rules[key].weight }}/5.</p>
    <p v-if="raw == null">Bewertung offen. Fehlende Pflichtwerte bleiben ungeklärt.</p>
    <small v-if="profile.advanced">{{ lower(key) ? 'Kleinere' : 'Größere' }} Werte sind günstiger. Persönliche Gewichtung und Datenabdeckung bestimmen den Beitrag zur Gesamtpassung.</small>
  </details>
</template>
<script setup lang="ts">
import { metrics, fmt, display, type Town } from '~/utils/explore'
import { ids, lower, points, type Key, type Profile } from '~/utils/detailed'
const props=defineProps<{town?:Town;profile:Profile}>()
const key=ref<Key>('forest')
const raw=computed(()=>{const v=props.town?.[key.value];return Array.isArray(v)?v[1]:v})
const result=computed(()=>raw.value==null?null:points(key.value,raw.value,props.profile.rules[key.value].ideal))
</script>
