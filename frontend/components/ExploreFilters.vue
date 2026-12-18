<template>
  <form class="filters" @submit.prevent="apply">
    <div class="panel-head">
      <h2>Suchprofil</h2>
      <button type="button" class="link" @click="reset">Zurücksetzen</button>
    </div>
    <div class="scroll">
      <div class="block-pad">
        <div class="pair modes">
          <button
            type="button"
            class="control"
            :aria-pressed="profile.advanced"
            @click="profile.advanced = true"
          >
            Detailliert</button
          ><button
            type="button"
            class="control"
            :aria-pressed="!profile.advanced"
            @click="profile.advanced = false"
          >
            Einfach
          </button>
        </div>
        <small>{{
          profile.advanced
            ? 'Einzelwerte deutschlandweit gewichten'
            : 'Bisherige Kategorien mit begrenzter Abdeckung'
        }}</small>
        <select v-if="profile.advanced" aria-label="Direkt zu einer Gruppe" @change="jump">
          <option value="">Einzelwerte bearbeiten …</option>
          <option v-for="(g, i) in groups" :key="g.name" :value="i">{{ g.name }}</option>
        </select>
        <details class="saved-profiles">
          <summary>Meine Profile ({{ profiles.length }})</summary>
          <label>Entwurf speichern<input v-model="name" maxlength="55" placeholder="Profilname" /></label>
          <button type="button" class="control" :disabled="!name.trim() || invalid" @click="save">
            Profil speichern
          </button>
          <div v-for="(item, i) in profiles" :key="item.name" class="line">
            <button class="link" type="button" @click="load(item)">{{ item.name }}</button><button
              type="button"
              :aria-label="item.name + ' löschen'"
              @click="remove(i)"
            >
              ×
            </button>
          </div>
          <small role="status">{{
            message || 'Lokal in diesem Browser. Ein Klick lädt das Profil und wendet es an.'
          }}</small>
        </details>
      </div>
      <div class="block-pad">
        <details class="state-picker">
          <summary>Bundesländer <small>{{ stateSelectionName(regionDraft) }}</small></summary>
          <fieldset>
            <legend class="sr-only">Suchgebiet</legend>
            <button type="button" class="link" @click="regionDraft=[]">Ganz Deutschland</button>
            <label v-for="s in germanStates" :key="s.code">
              <input type="checkbox" v-model="regionDraft" :value="s.code" />{{s.name}}
            </label>
          </fieldset>
        </details>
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
      <IndicatorFilters v-if="profile.advanced" :profile="profile" :caps="caps" />
      <details v-else open>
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
      <details v-if="!profile.advanced">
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
            <label v-if="!profile.advanced"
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
          <label v-if="!profile.advanced"
            >Nähe gewichten · {{ draft.university_weight }}/5<input
              v-model.number="draft.university_weight"
              type="range"
              min="0"
              max="5"
          /></label>
          <small
            >{{
              profile.advanced
                ? 'Auswahl bestimmt den nächsten passenden Hochschulort. Grenze und Gewicht unter Verkehr & Hochschulen.'
                : 'Bei Fach, Art oder Rang gelten ohne eigene Angabe 30 km.'
            }}
            Fachprofile sind unvollständig. Der DFG-Rang misst Forschungsförderung 2020–22.</small
          >
        </div>
      </details>
      <NuxtLink class="sub-link" to="/methodik">Methodik und Quellen ↗</NuxtLink>
    </div>
    <div class="apply">
      <small v-if="invalid" role="alert"
        >Grenzen und Eingaben prüfen. Ein Gruppenminimum benötigt mindestens ein Einzelgewicht.</small
      ><button class="primary" :disabled="invalid">Filter anwenden <DeskIcon name="arrow" /></button>
    </div>
  </form>
</template>
<script setup lang="ts">
import { germanStates, selectedStateCodes, stateSelectionName } from '~/composables/useGermanStates'
import { DEFAULT_FINDER_PREFERENCES, type FinderPreferences } from '~/composables/usePreferenceQuery'
import { recommendationCategories } from '~/utils/recommendationConfig'
import { finderPresets } from '~/utils/finderPresets'
import { fields, kinds } from '~/utils/universities'
import { limits } from '~/utils/explore'
import { fresh, valid, groups, type Profile } from '~/utils/detailed'
const props = defineProps<{ states:string[]; profile: Profile; prefs: FinderPreferences; limits: typeof limits }>()
const emit = defineEmits<{ apply: [FinderPreferences, typeof limits, Profile,string[]] }>()
const copy = <T,>(v: T): T => JSON.parse(JSON.stringify(v))
const profile = ref(copy(props.profile))
const regionDraft=ref([...props.states])
const draft = ref({ ...props.prefs }),
  caps = ref({ ...props.limits })
watch(
  () => props.prefs,
  (p) => {
    profile.value = copy(props.profile)
    draft.value = { ...p }
    caps.value = { ...props.limits }
  },
)
watch(() => props.states, codes => {regionDraft.value=[...codes]})
function jump(event: Event) {
  const select = event.target as HTMLSelectElement
  if (!select.value) return
  const group = select.form?.querySelectorAll<HTMLDetailsElement>('.indicator-group')[Number(select.value)]
  select.value = ''
  if (group) {
    group.open = true
    group.querySelector('summary')?.focus()
    group.scrollIntoView({ block: 'start' })
  }
}
function preset(key: string) {
  const p = finderPresets.find((v) => v.key === key)
  Object.assign(draft.value, p?.weights || {}, { preset: p?.key ?? null })
}
const invalid = computed(
  () =>
    (profile.value.advanced && !valid(normalized())) ||
    (draft.value.population_min != null &&
      String(draft.value.population_max ?? '') !== '' &&
      Number(draft.value.population_min) > Number(draft.value.population_max)),
)
function clean<T extends object>(v: T): T {
  return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, x === '' ? null : x])) as T
}
function apply() {
  emit('apply', clean(draft.value), clean(caps.value), normalized(),selectedStateCodes(regionDraft.value))
}
function normalized() {
  const p = copy(profile.value)
  p.minimums = p.minimums.map((v) => (String(v) === '' ? null : v))
  for (const r of Object.values(p.rules)) if (String(r.limit) === '') r.limit = null
  p.rules.house = { ...p.rules.house, limit: clean(caps.value).house }
  p.rules.land = { ...p.rules.land, limit: clean(caps.value).land }
  return p
}
type Saved = { states?:string[]; name: string; p: FinderPreferences; c: typeof limits; d: Profile }
const profiles = ref<Saved[]>([]),
  name = ref(''),
  message = ref('')
const storage = 'wohnort.profiles.v1'
onMounted(() => {
  try {
    profiles.value = JSON.parse(localStorage.getItem(storage) || '[]')
  } catch {
    message.value = 'Profile konnten nicht geladen werden.'
  }
})
function persist(next: Saved[]) {
  try {
    localStorage.setItem(storage, JSON.stringify(next))
    profiles.value = next
    message.value = 'Profile gespeichert.'
  } catch {
    message.value = 'Speichern fehlgeschlagen.'
  }
}
function save() {
  const title = name.value.trim()
  if (!title || invalid.value) return
  if (profiles.value.some((x) => x.name === title) && !confirm('Profil überschreiben?')) return
  persist([
    ...profiles.value.filter((x) => x.name !== title),
    { states:selectedStateCodes(regionDraft.value), name: title, p: clean(draft.value), c: clean(caps.value), d: normalized() },
  ])
}
function load(x: Saved) {
  regionDraft.value=selectedStateCodes(x.states??x.p.state_code)
  name.value = x.name
  draft.value = copy(x.p)
  caps.value = copy(x.c)
  profile.value = copy(x.d)
  apply()
  message.value = 'Geladen · ' + x.name
}
function remove(i: number) {
  if (confirm('Profil löschen?')) persist(profiles.value.filter((_, j) => j !== i))
}
function reset() {
  regionDraft.value=[]
  profile.value = fresh()
  name.value = ''
  draft.value = { ...DEFAULT_FINDER_PREFERENCES }
  caps.value = { ...limits }
  apply()
}
</script>
