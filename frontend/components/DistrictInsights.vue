<template>
  <section id="kreisdaten" class="scroll-mt-24 space-y-4 rounded-xl border bg-white p-5">
    <h2 class="text-lg font-semibold">Kriminalität und Wirtschaft im Kreis</h2>
    <div class="grid gap-3 sm:grid-cols-2">
      <article class="rounded-lg border p-3">
        <h3 class="font-semibold">Arbeitslosenquote</h3>
        <template v-if="data.unemployment">
          <p class="text-xl">{{ number.format(data.unemployment.rate_pct) }} %</p>
          <p class="text-sm">{{ data.unemployment.district }} · {{ data.unemployment.month }}</p>
          <p class="text-xs text-slate-600">Bundesagentur für Arbeit · Anteil an allen zivilen Erwerbspersonen</p>
        </template>
        <p v-else>Keine Kreisangabe verfügbar.</p>
      </article>
      <article class="rounded-lg border p-3">
        <h3 class="font-semibold">Verfügbares Einkommen pro Einwohner</h3>
        <template v-if="data.income">
          <p class="text-xl">{{ number.format(data.income.disposable_income_eur_per_resident) }} € / Jahr</p>
          <p class="text-sm">{{ data.income.district }} · {{ data.income.year }}</p>
          <p class="text-xs text-slate-600">Volkswirtschaftliche Gesamtrechnungen der Länder · Jahresdurchschnitt pro Person</p>
        </template>
        <p v-else>Keine Kreisangabe verfügbar.</p>
      </article>
    </div>
    <h3 class="font-semibold">Polizeilich registrierte Straftaten</h3>
    <template v-if="data.crime.length">
      <p class="text-sm">{{ data.crime[0].district }} · BKA, Polizeiliche Kriminalstatistik {{ data.crime[0].year }}</p>
      <p v-if="total"><strong>{{ number.format(total.recorded_cases) }} Fälle insgesamt</strong> · {{ number.format(total.rate_per_100k) }} je 100.000 Einwohner</p>
      <details>
        <summary class="cursor-pointer">Nach Delikt aufschlüsseln</summary>
        <p class="my-2 text-sm text-slate-600">Deliktgruppen können sich überschneiden. Die Gesamtsumme stammt aus der PKS.</p>
        <table class="w-full text-left text-sm">
          <thead><tr><th>Deliktgruppe</th><th class="text-right">Fälle</th><th class="text-right">Je 100.000</th></tr></thead>
          <tbody><tr v-for="row in offences" :key="row.offense_code" class="border-t">
            <td class="py-1">{{ row.offense }}</td><td class="text-right">{{ number.format(row.recorded_cases) }}</td>
            <td class="text-right">{{ number.format(row.rate_per_100k) }}</td>
          </tr></tbody>
        </table>
      </details>
    </template>
    <p v-else>Keine PKS-Angabe für diesen Kreis verfügbar.</p>
  </section>
</template>

<script setup lang="ts">
import type { SettlementContext } from '~/types/api'

const props = defineProps<{ data: SettlementContext }>()
const number = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 1 })
const total = computed(() => props.data.crime.find(r => r.offense_code === '------'))
const offences = computed(() => props.data.crime.filter(r => r.offense_code !== '------'))
</script>
