<template>
  <div class="block-pad">
    <label
      >Vorlage für Gewichte<select aria-label="Vorlage für Gewichte" value="" @change="template($event)">
        <option value="">Individuell</option>
        <option v-for="(_, name) in templates" :key="name">{{ name }}</option>
        <option>Alle Gewichte aus</option>
      </select></label
    >
    <details>
      <summary>Wie funktionieren Gewichte und Grenzen?</summary>
      <small
        >Gewichte von 0 bis 5. Das Gruppengewicht verteilt sich auf die aktiven Werte. Grenzen gelten auch bei
        Gewicht 0. Der Idealwert gibt 100 Punkte.</small
      >
    </details>
    <div class="pair">
      <label
        >Passung ab<input v-model.number="caps.score" type="number" min="0" max="100" placeholder="Punkte"
      /></label>
      <label
        >Abdeckung ab (%)<input v-model.number="profile.coverage" required type="number" min="0" max="100"
      /></label>
    </div>
  </div>
  <details v-for="(g, i) in groups" :key="g.name" class="indicator-group">
    <summary>
      {{ g.name }}
      <span
        >{{ profile.groups[i] }}/5 ·
        {{
          g.keys.filter((k) => profile.rules[k].limit != null).length + Number(profile.minimums[i] != null)
        }}
        Pflicht</span
      >
    </summary>
    <div class="block-pad">
      <label
        >Gruppe gewichten · {{ profile.groups[i] }}/5<input
          type="range"
          min="0"
          max="5"
          v-model.number="profile.groups[i]"
      /></label>
      <label
        >Gruppe mindestens · Punkte<input
          type="number"
          min="0"
          max="100"
          step="any"
          placeholder="Offen"
          :aria-label="g.name + ' Mindestpunkte'"
          v-model.number="profile.minimums[i]"
      /></label>
      <small v-if="profile.minimums[i] != null"
        >Alle gewichteten Einzelwerte müssen für diese Grenze vorliegen.</small
      >
      <small v-if="g.hint">{{ g.hint }}</small>
      <div v-for="k in g.keys" :key="k" class="indicator">
        <template v-if="k === 'uni'"><h3>Hochschulen</h3><slot /></template>
        <b>{{ metrics[k][0] }} · {{ metrics[k][1] }}</b>
        <small>{{ metrics[k][2] }}</small>
        <label class="slider"
          >Gewicht<input
            type="range"
            :aria-label="metrics[k][0] + ' Gewicht'"
            min="0"
            max="5"
            v-model.number="profile.rules[k].weight"
          />{{ profile.rules[k].weight }}</label
        >
        <div class="pair">
          <label v-if="k !== 'house' && k !== 'land'"
            >Pflicht {{ lower(k) ? '≤' : '≥'
            }}<input
              type="number"
              :aria-label="metrics[k][0] + ' Grenze'"
              step="any"
              :min="k === 'growth' ? undefined : 0"
              placeholder="Offen"
              v-model.number="profile.rules[k].limit"
          /></label>
          <small v-else>Grenze im Kaufbudget</small>
          <label
            >Ideal {{ lower(k) ? '≤' : '≥'
            }}<input
              required
              type="number"
              :aria-label="metrics[k][0] + ' Ideal'"
              step="any"
              :min="k === 'growth' ? undefined : 0"
              v-model.number="profile.rules[k].ideal"
          /></label>
        </div>
        <small v-if="profile.rules[k].weight && !profile.groups[i]">Gruppe ohne Gewicht</small>
        <small>Ab dem Ideal 100 Punkte. In Richtung des Referenzwerts ({{ specs[k][2] }} {{ metrics[k][1] }}) sinkt die Bewertung linear. Fehlende Werte bleiben offen.</small>
      </div>
    </div>
  </details>
  <div class="block-pad">
    <small
      >Schule, Betreuung, Versorgung, Altersanteil, Wachstum und Gigabit aus dem
      <a
        href="https://deutschlandatlas.bund.de/fileadmin/Downloaddateien/HA26/Indikatoren_Deutschlandatlas_HA26.pdf"
        target="_blank"
        rel="noopener"
        >Deutschlandatlas 10/2026 ↗</a
      >
      (Thünen, © OpenStreetMap, amtliche Statistik, BBSR und Breitbandatlas). Unterschiedliche
      Berichtsjahre.</small
    >
  </div>
</template>
<script setup lang="ts">
import { groups, lower, specs, templates, fresh, type Profile } from '~/utils/detailed'
import { metrics, type limits } from '~/utils/explore'
const props = defineProps<{ profile: Profile; caps: typeof limits }>()
function template(e: Event) {
  const select = e.target as HTMLSelectElement,
    name = select.value
  if (!name) return
  const base = fresh()
  props.profile.groups = [...(templates[name] ?? groups.map(() => 0))]
  for (const g of groups)
    for (const k of g.keys) props.profile.rules[k].weight = templates[name] ? base.rules[k].weight : 0
  if (name === 'Natur & Ruhe') props.profile.rules.density.weight = 4
  select.value = ''
}
</script>
