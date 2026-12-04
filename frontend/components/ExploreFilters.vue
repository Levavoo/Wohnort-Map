<template>
  <form class="filters" @submit.prevent="apply">
    <div class="panel-head">
      <h2>Suchprofil</h2>
      <button type="button" class="link" @click="reset">Zurücksetzen</button>
    </div>
    <div class="scroll">
      <div class="block-pad">
        <label
          >Bundesland<select v-model="draft.state_code">
            <option :value="null">Ganz Deutschland</option>
            <option v-for="s in germanStates" :key="s.code" :value="s.code">{{ s.name }}</option>
          </select></label
        >
        <div class="pair">
          <label
            >Einwohner ab<input
              v-model.number="draft.population_min"
              type="number"
              min="0"
              placeholder="Min." /></label
          ><label
            >bis<input v-model.number="draft.population_max" type="number" min="0" placeholder="Max."
          /></label>
        </div>
      </div>
      <details open>
        <summary>Kaufbudget</summary>
        <div class="block-pad">
          <div class="pair">
            <label
              >Haus · €/m²<input
                v-model.number="caps.house"
                type="number"
                min="0"
                placeholder="Max." /></label
            ><label
              >Bauland · €/m²<input v-model.number="caps.land" type="number" min="0" placeholder="Max."
            /></label>
          </div>
          <small>Preisspannen 2024. Als passend zählt nur ein vollständig gedecktes Preisband.</small>
        </div>
      </details>
      <details open>
        <summary>Gewichtung & Mindestwerte</summary>
        <div class="block-pad">
          <select
            aria-label="Gewichtungsprofil"
            :value="draft.preset || ''"
            @change="preset(($event.target as HTMLSelectElement).value)"
          >
            <option value="">Individuell</option>
            <option v-for="p in finderPresets" :key="p.key" :value="p.key">{{ p.label }}</option>
          </select>
          <div class="weight"><small>Kategorie</small><small>Gewicht 0–5</small><small>Min. %</small></div>
          <div v-for="c in recommendationCategories" :key="c.key" class="weight" :title="c.description">
            <span>{{ c.key === 'safety' ? 'Verkehrssicherheit' : c.label }}</span>
            <label class="slider"
              ><input
                v-model.number="draft[c.weightKey]"
                :aria-label="c.label + ' Gewicht'"
                type="range"
                min="0"
                max="5"
                @input="draft.preset = null"
              />{{ draft[c.weightKey] }}</label
            >
            <input
              v-model.number="draft[c.minScoreKey]"
              :aria-label="c.label + ' Minimum'"
              type="number"
              min="0"
              max="100"
              placeholder="–"
            />
          </div>
          <div class="pair">
            <label
              >Passung ab<input
                v-model.number="caps.score"
                type="number"
                min="0"
                max="100"
                placeholder="Punkte" /></label
            ><label
              >Abdeckung ab<input
                v-model.number="draft.coverage_min"
                type="number"
                min="0"
                max="100"
                placeholder="%"
            /></label>
          </div>
        </div>
      </details>
      <details>
        <summary>Kriminalität, Arbeit & Natur</summary>
        <div class="block-pad">
          <label
            >Straftaten je 100.000 · Kreis<input
              v-model.number="caps.crime"
              type="number"
              min="0"
              placeholder="Max."
          /></label>
          <label
            >Verfügbares Jahreseinkommen pro Kopf · Kreis<input
              v-model.number="caps.income"
              type="number"
              min="0"
              placeholder="Min. €"
          /></label>
          <div class="pair">
            <label
              >Arbeitslosigkeit<input
                v-model.number="caps.jobs"
                type="number"
                min="0"
                max="100"
                step="any"
                placeholder="Max. %" /></label
            ><label
              >Waldanteil<input
                v-model.number="caps.forest"
                type="number"
                min="0"
                max="100"
                step="any"
                placeholder="Min. %"
            /></label>
          </div>
        </div>
      </details>
      <details>
        <summary>Hochschulen</summary>
        <div class="block-pad">
          <label
            >Fachprofil<select v-model="draft.university_field">
              <option :value="null">Alle Fächer</option>
              <option v-for="f in fields" :key="f">{{ f }}</option>
            </select></label
          >
          <label
            >Hochschulart<select v-model="draft.university_kind">
              <option :value="null">Alle Arten</option>
              <option v-for="k in kinds" :key="k">{{ k }}</option>
            </select></label
          >
          <div class="pair">
            <label
              >Luftlinie bis<input
                v-model.number="draft.university_km"
                type="number"
                min="1"
                max="500"
                placeholder="km" /></label
            ><label
              >DFG-Rang bis<input
                v-model.number="draft.university_top"
                type="number"
                min="1"
                max="113"
                placeholder="Max."
            /></label>
          </div>
          <label
            >Nähe gewichten · {{ draft.university_weight }}/5<input
              v-model.number="draft.university_weight"
              type="range"
              min="0"
              max="5"
          /></label>
          <small
            >Bei Fach, Art oder Rang gelten ohne eigene Angabe 30 km. Fachprofile sind unvollständig. Der
            DFG-Rang misst Forschungsförderung 2020–22.</small
          >
        </div>
      </details>
      <NuxtLink class="sub-link" to="/methodik">Methodik und Quellen ↗</NuxtLink>
    </div>
    <div class="apply">
      <small v-if="invalid" role="alert">Einwohnergrenzen prüfen.</small
      ><button class="primary" :disabled="invalid">Filter anwenden <DeskIcon name="arrow" /></button>
    </div>
  </form>
</template>
<script setup lang="ts">
import { germanStates } from '~/composables/useGermanStates'
import { DEFAULT_FINDER_PREFERENCES, type FinderPreferences } from '~/composables/usePreferenceQuery'
import { recommendationCategories } from '~/utils/recommendationConfig'
import { finderPresets } from '~/utils/finderPresets'
import { fields, kinds } from '~/utils/universities'
import { limits } from '~/utils/explore'
const props = defineProps<{ prefs: FinderPreferences; limits: typeof limits }>()
const emit = defineEmits<{ apply: [FinderPreferences, typeof limits] }>()
const draft = ref({ ...props.prefs }),
  caps = ref({ ...props.limits })
watch(
  () => props.prefs,
  (p) => {
    draft.value = { ...p }
    caps.value = { ...props.limits }
  },
)
watch(
  () => props.prefs.state_code,
  (code) => {
    draft.value.state_code = code
  },
)
function preset(key: string) {
  const p = finderPresets.find((v) => v.key === key)
  Object.assign(draft.value, p?.weights || {}, { preset: p?.key ?? null })
}
const invalid = computed(
  () =>
    draft.value.population_min != null &&
    String(draft.value.population_max ?? '') !== '' &&
    Number(draft.value.population_min) > Number(draft.value.population_max),
)
function clean<T extends object>(v: T): T {
  return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, x === '' ? null : x])) as T
}
function apply() {
  emit('apply', clean(draft.value), clean(caps.value))
}
function reset() {
  draft.value = { ...DEFAULT_FINDER_PREFERENCES }
  caps.value = { ...limits }
  apply()
}
</script>
