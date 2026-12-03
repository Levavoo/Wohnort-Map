<template>
  <div class="space-y-2 text-sm">
    <p class="text-xs leading-5 text-slate-600">Studierende je Meldung im WS 2025/26 · Destatis. Fachprofile sind eine Auswahl. Studienangebote vor Ort bitte einzeln prüfen.</p>
    <p class="text-xs leading-5 text-slate-600">
      <a class="underline" href="https://foerderatlas.dfg.de/daten/dfg-bewilligungen-fuer-2020-bis-2022-nach-hochschulen-und-fachgebieten-2/">DFG-Förderatlas 2024</a>
      · Rang nach bewilligten Forschungsmitteln 2020–2022 für die gesamte Hochschule unter einzeln ausgewiesenen deutschen Einrichtungen. Große Hochschulen haben hier Vorteile. Der Rang bewertet keine Lehrqualität.
    </p>
    <details v-for="s in sites" :key="s.id" class="rounded-lg border p-3">
      <summary class="cursor-pointer">
        <strong>{{ s.town }}</strong> · {{ s.name }}
        <span v-if="s.km != null"> · ca. {{ s.km.toLocaleString('de-DE', { maximumFractionDigits: 1 }) }} km</span>
        <span class="mt-1 block text-xs text-slate-600">{{ s.students.toLocaleString('de-DE') }} Studierende · {{ s.fields.join(' · ') || 'Fachprofil offen' }} ·
          {{ s.dfg ? 'DFG ' + ranks[s.dfg][0].rank + '/' + ranks[s.dfg][0].count : 'Kein separater DFG-Rang' }}
        </span>
      </summary>
      <p class="my-2">{{ s.kind }} · {{ s.state }} · {{ s.location }}</p>
      <p v-if="s.dfg" class="mb-2 text-teal-800">Größte Forschungsgebiete nach DFG-Mitteln · {{ [...ranks[s.dfg]].slice(1).sort((a,b) => b.millions - a.millions).slice(0,3).map(r => r.field).join(' · ') || 'Keine Einzelwerte' }}</p>
      <table v-if="s.dfg" class="w-full text-left text-xs tabular-nums">
        <caption class="text-left">DFG-Bewilligungen nach Fachgebiet · nur positive ausgewiesene Beträge</caption>
        <thead><tr><th>Gebiet</th><th>Rang</th><th class="text-right">Mio. €</th></tr></thead>
        <tbody><tr v-for="r in ranks[s.dfg]" :key="r.field" class="border-t">
          <td class="py-1">{{ r.field }}</td><td>{{ r.rank }}/{{ r.count }}</td>
          <td class="text-right">{{ r.millions.toLocaleString('de-DE') }}</td>
        </tr></tbody>
      </table>
    </details>
  </div>
</template>
<script setup lang="ts">
import type { Directory, Site } from '~/utils/universities'
defineProps<{ sites: Site[]; ranks: Directory['ranks'] }>()
</script>
