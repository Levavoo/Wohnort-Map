<template>
  <aside v-if="info" class="border-b border-amber-200 bg-amber-50 px-4 py-2 text-center text-sm text-slate-900">
    <strong>Windows · {{ info.mode }}</strong>
    <template v-if="info.total">
      · {{ info.scored.toLocaleString('de-DE') }} von {{ info.total.toLocaleString('de-DE') }} Gemeinden mit klassischen Scores.
      <details class="mx-auto max-w-3xl">
        <summary class="cursor-pointer underline">Datenumfang und Internetzugriff</summary>
        <p>Das detaillierte Profil nutzt die Einzelwerte unabhängig von diesen Listen. Die klassische Rangfolge berücksichtigt nur Gemeinden aus den verfügbaren Top-100-Listen je Bundesland und Kategorie.
          Die Auswahl bevorzugt Orte mit hohen Einzelwerten. Auf der Karte sind fehlende Bewertungen schraffiert.</p>
        <p>Ortsdetails und Einrichtungen werden beim Öffnen über die öffentliche Wohnort-Kompass-API geladen.
          Dabei wird der gewählte Ort übermittelt. Kartenkacheln kommen von OpenStreetMap.
          Preise, Kreisdaten und Hochschulen liegen lokal vor. Gemeindegrenzen vereinfacht nach © GeoBasis-DE / BKG (2026), dl-de/by-2-0. Ortsdaten und Scores vom Wohnort-Kompass (OK Lab Flensburg).</p>
      </details>
    </template>
  </aside>
</template>
<script setup lang="ts">
const { data: info } = useFetch<{ mode: string; total: number; scored: number }>('/desktop-info', { server: false })
</script>
