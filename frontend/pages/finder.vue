<template>
  <div
    class="desk"
    @keydown.esc="layers = false; search = ''; mobile = ''"
  >
    <header class="mast">
      <button
        class="brand"
        @click="tab = 'map'; scope('')"
      >
        <DeskIcon name="map" />Wohnort<span>kompass</span>
      </button>
      <nav aria-label="Arbeitsbereich">
        <button
          v-for="item in tabs"
          :key="item.id"
          :class="{ active: tab === item.id }"
          :aria-pressed="tab === item.id"
          @click="tab = item.id; mobile = ''"
        >
          <DeskIcon :name="item.icon" />{{ item.name
          }}<sup v-if="item.id === 'saved' && saved.length">{{ saved.length }}</sup>
        </button>
      </nav>
      <details class="about">
        <summary>{{ desktop ? 'Daten · Vorschau' : 'Daten & Hilfe' }}</summary>
        <div class="floating">
          <DesktopNotice v-if="desktop" /><NuxtLink to="/methodik">Methodik & Quellen</NuxtLink
          ><NuxtLink to="/classic">Klassischer Finder</NuxtLink
          ><NuxtLink to="/start">Projektübersicht</NuxtLink><NuxtLink to="/datenschutz">Datenschutz</NuxtLink
          ><NuxtLink to="/impressum">Impressum</NuxtLink>
        </div>
      </details>
    </header>
    <div class="tools">
      <button class="control" :aria-pressed="left" @click="toggle('left')">
        <DeskIcon name="filter" />Filter<span v-if="filterCount"> · {{ filterCount }}</span>
      </button>
      <div class="search">
        <DeskIcon name="search" /><input
          v-model="search"
          type="search"
          placeholder="Ort, PLZ oder Gemeindeschlüssel"
          aria-label="Ort suchen"
          @keydown.enter.prevent="suggestions[0] && pick(suggestions[0].ars)"
          @blur="hideSearch"
        />
        <div v-if="search.trim().length >= 2" class="floating">
          <button v-for="t in suggestions" :key="t.ars" @mousedown.prevent @click="pick(t.ars)">
            <b>{{ t.name }}</b><small
              >{{ t.district || stateName(t.ars.slice(0, 2)) }} · {{ t.ars }}</small
            ></button
          ><small v-if="!suggestions.length">Keine lokalen Treffer</small>
        </div>
      </div>
      <button v-if="states.length" aria-label="Suchgebiet auf ganz Deutschland zurücksetzen" class="crumb" @click="scope('')">
        {{ areaName }} <DeskIcon name="close" />
      </button>
      <span class="spacer" />
      <label v-if="tab === 'map'" class="theme"
        ><span>Färbung</span
        ><select v-model="metric" aria-label="Kartenfarbe">
          <option v-for="k in mapKeys" :key="k" :value="k">{{ metrics[k][0] }}</option>
        </select></label
      >
      <div v-if="tab === 'map'" class="layerbox">
        <button class="control" :aria-expanded="layers" @click="layers = !layers">
          <DeskIcon name="layers" />Ebenen
        </button>
        <div class="floating" v-if="layers">
          <b>Standorte</b> <label><input v-model="universities" type="checkbox" /> Hochschulstandorte anzeigen</label
          ><label><input v-model="airports" type="checkbox" /> Linienflughäfen</label>
          <small>Hochschulorte nach Fach, Art und Rang · GeoNames CC BY. Flughäfen · OurAirports.</small>
          <b>Naturgefahren</b>
          <label><input v-model="floodDepth" type="checkbox" /> Überflutungstiefe · HQ100</label>
          <small>Baden-Württemberg · Flusshochwasser · Online-Karte der LUBW</small>
          <b>In der Gemeinde</b><small v-if="!selected">Zuerst eine Gemeinde wählen.</small>
          <label v-for="a in amenities" :key="a[0]"
            ><input v-model="enabled" type="checkbox" :disabled="!selected" :value="a[0]" />{{ a[1] }}
            {{ counts[a[0]] ?? '' }}</label
          >
          <button class="control" @click="layers = false">Schließen</button>
        </div>
      </div>
      <button v-if="tab === 'map'" class="control" :aria-pressed="right" @click="toggle('right')">
        <DeskIcon name="list" />Details
      </button>
    </div>
    <div v-if="error" role="alert" class="warning">
      {{ error }} <button @click="reload">Erneut laden</button>
    </div>
    <div class="work" @click="layers = false">
      <aside class="left pane" :class="{ hiddenDesk: !left, mobileOpen: mobile === 'left' }">
        <ExploreFilters :states="states" :profile="profile" :prefs="prefs" :limits="caps" @apply="apply" />
      </aside>
      <section v-show="tab === 'map'" class="map-wrap">
        <ExploreMap
          ref="map"
          :states="states"
          :metric="metric"
          :town="selected"
          :rows="byId"
          :summary="summary"
          :share="hasThreshold"
          :preferences="prefs"
          :enabled="enabled"
          :show-universities="universities"
          :show-airports="airports"
          :flood-depth="floodDepth"
          @state="scope"
          @pick="pick"
          @sites="showSites"
          @counts="counts = $event"
        />
        <button class="mobile-count primary" @click="mobile = 'right'">
          {{ fmt(matches.length) }} Treffer anzeigen
        </button>
      </section>
      <aside
        v-if="tab === 'map'"
        class="right pane"
        :class="{ hiddenDesk: !right, mobileOpen: mobile === 'right' }"
      >
        <template v-if="sites.length && universityData">
          <div class="panel-head">
            <h2>{{ sites[0].town }}</h2>
            <button
              aria-label="Schließen"
              @click="sites = []; mobile = ''"
            >
              <DeskIcon name="close" />
            </button>
          </div>
          <div class="scroll block-pad"><UniversityList :sites="sites" :ranks="universityData.ranks" /></div>
        </template>
        <template v-else-if="selected">
          <div class="panel-head">
            <button
              @click="selection = ''; map?.fit()"
            >
              <DeskIcon name="back" />Treffer</button
            ><button
              aria-label="Details schließen"
              @click="right = false; mobile = ''"
            >
              <DeskIcon name="close" />
            </button>
          </div>
          <div class="scroll profile" :key="selected.ars">
            <div class="block-pad">
              <small>{{ stateName(selected.ars.slice(0,2)) }} · {{ selected.district || selected.ars }}</small>
              <div class="line">
                <h1>{{ selected.name }}</h1>
                <button
                  class="bookmark"
                  :aria-pressed="saved.includes(selected.ars)"
                  aria-label="Ort merken"
                  @click="save(selected.ars)"
                >
                  <DeskIcon name="save" />
                </button>
              </div>
              <div class="line">
                <span :class="'status ' + selected.status">{{ statusText[selected.status] }}</span><b
                  >{{ fmt(selected.score) }} / 100</b
                >
              </div>
              <small v-if="profile.advanced"
                >{{ selected.passed }} von {{ selected.required }} Grenzen erfüllt ·
                {{ fmt(selected.coverage) }} % gewichtete Daten</small
              >
              <small v-for="r in selected.reasons" :key="r">{{ r }}</small>
              <div class="pair">
                <button class="control" @click="compare(selected.ars)">
                  {{ compared.includes(selected.ars) ? 'Entfernen' : 'Vergleichen +' }}</button><NuxtLink
                  class="primary"
                  :to="{query: {...route.query, ort:selected.slug}}"
                  >Ortsprofil <DeskIcon name="arrow"
                /></NuxtLink>
              </div>
            </div>
            <div class="block-pad" v-if="profile.advanced && (highlights.best || highlights.missing)">
              <small v-if="highlights.best"><b>Höchste Einzelwerte</b> · {{ highlights.best }}</small>
              <small v-if="highlights.weak"><b>Unter 80 Punkten</b> · {{ highlights.weak }}</small>
              <small v-if="highlights.missing"><b>Ohne Punkteangabe</b> · {{ highlights.missing }}</small>
            </div>
            <details v-if="profile.advanced">
              <summary>Wie entsteht die Passung?</summary>
              <div class="block-pad">
                <small
                  >100 Punkte am Ideal oder besser. Fehlende Werte bleiben offen. Gewichte verteilen sich
                  innerhalb jeder Gruppe. Der Gesamtwert nutzt nur verfügbare Anteile.</small
                >
                <div v-for="g in breakdown" :key="g.name" class="explain">
                  <div class="line">
                    <b>{{ g.name }} · {{ g.weight }}/5</b><b>{{ fmt(g.score) }}</b>
                  </div>
                  <div v-for="x in g.entries" :key="x.key" class="explain">
                    <div class="line">
                      <span>{{ metrics[x.key][0] }}</span><b>{{
                        x.weight ? fmt(x.points) + ' P.' : 'Nur Grenze'
                      }}</b>
                    </div>
                    <small
                      >{{ display(selected[x.key], metrics[x.key][1]) }} · Ideal
                      {{ lower(x.key) ? '≤' : '≥' }} {{ fmt(profile.rules[x.key].ideal) }} · Gewicht
                      {{ profile.rules[x.key].weight }}/5</small
                    >
                    <small v-if="profile.rules[x.key].limit != null"
                      >Pflicht {{ lower(x.key) ? '≤' : '≥' }} {{ fmt(profile.rules[x.key].limit) }}</small
                    ><small>{{ metrics[x.key][2] }}{{ x.points == null ? ' · Bewertung offen' : '' }}</small>
                  </div>
                </div>
                <small v-if="!breakdown.length"
                  >Keine Einzelwerte gewichtet. Nur Grenzen werden geprüft.</small
                >
              </div>
            </details>
            <div class="block-pad">
              <h3>Kaufmarkt · 2024</h3>
              <div v-for="k in priceKeys" :key="k" class="stat">
                <span>{{ metrics[k][0] }}</span><b>{{ display(selected[k], metrics[k][1]) }}</b>
              </div>
              <small
                >Trend seit 2020.
                {{
                  selected.areas > 1
                    ? 'Spanne über ' + selected.areas + ' Marktgebiete.'
                    : 'Regionale Preisbänder.'
                }}</small
              >
            </div>
            <div class="block-pad">
              <h3>Ort & Umfeld</h3>
              <div v-for="k in localKeys" :key="k" class="stat" :title="metrics[k][2]">
                <span>{{ metrics[k][0] }}</span><b>{{ display(selected[k], metrics[k][1]) }}</b>
              </div>
              <small
                >Kriminalität, Einkommen und Arbeit auf Kreisebene. Hochschulen nach gewähltem Profil,
                Entfernungen als Luftlinie.</small
              >
            </div>
            <details>
              <summary>
                {{ profile.advanced ? 'Frühere Kategorien · separat' : 'Passung nach Kategorie' }}
              </summary>
              <div class="block-pad">
                <div class="stat" v-for="c in recommendationCategories" :key="c.key">
                  <span>{{ c.label }}</span><b>{{ fmt(selected.categories[c.key]) }}</b>
                </div>
              </div>
            </details>
            <details @toggle="marketOpen = ($event.target as HTMLDetailsElement).open">
              <summary>Preisentwicklung im Detail</summary>
              <MarketHistory v-if="marketOpen" :ars="selected.ars" />
            </details>
            <details
              v-if="selected.lat != null && selected.lon != null"
              @toggle="uniOpen = ($event.target as HTMLDetailsElement).open"
            >
              <summary>Hochschulen im Umkreis</summary>
              <NearbyUniversities v-if="uniOpen" :lat="selected.lat" :lon="selected.lon" />
            </details>
            <NuxtLink class="sub-link" :to="{query: {...route.query, ort:selected.slug}, hash:'#kreisdaten'}"
              >Straftaten nach Art und Wirtschaft ↗</NuxtLink
            >
          </div>
        </template>
        <template v-else>
          <div class="panel-head">
            <h2>{{ areaName }}</h2>
            <button
              aria-label="Treffer ausblenden"
              @click="right = false; mobile = ''"
            >
              <DeskIcon name="close" />
            </button>
          </div>
          <div class="block-pad totals">
            <div>
              <strong>{{ fmt(matches.length) }}</strong> passende Gemeinden
            </div>
            <small
              >{{ fmt(failed) }} verfehlt · {{ fmt(scoped.length - matches.length - failed) }} offen ·
              {{ fmt(scoped.length) }} gesamt</small
            >
            <details v-if="geographicFilter"><summary>{{ universityPlaces.length }} {{ prefs.university_mode === 'host' ? 'Hochschulorte' : 'Gemeinden im Umkreis' }}</summary>
              <button v-for="t in universityPlaces.slice(0,100)" :key="t.ars" class="control" @click="pick(t.ars)">{{ t.name }}</button>
              <small v-if="universityPlaces.length > 100">Erste 100 Orte</small></details>
            <div class="meter">
              <i :style="{ width: percent(matches.length) }" /><i :style="{ width: percent(failed) }" />
            </div>
            <small v-if="profile.advanced"
              >Detailliertes Profil · {{ profile.coverage }} % Mindestabdeckung der Gewichte. Fehlende
              Pflichtwerte bleiben offen. Bei teilweiser Abdeckung können auch Preise fehlen.</small
            ><small v-else-if="desktop">Vorschau mit unvollständigen Scores. Details unter „Daten“.</small>
          </div>
          <div class="panel-head">
            <h3>Treffer im Gesamtprofil</h3>
            <button class="link" @click="tab = 'rank'">Alle anzeigen <DeskIcon name="arrow" /></button>
          </div>
          <div class="scroll">
            <button v-for="(t, i) in matches.slice(0, 40)" :key="t.ars" class="hit" @click="pick(t.ars)">
              <span>{{ i + 1 }}</span><span
                ><b>{{ t.name }}</b
                ><small
                  >{{ t.district || stateName(t.ars.slice(0, 2)) }} · {{ fmt(t.pop) }} Einw.
                  <template v-if="profile.advanced">· {{ fmt(t.coverage) }} % Daten</template></small
                ></span
              ><b>{{ fmt(t.score) }}</b>
            </button>
            <p v-if="!busy && !matches.length" class="block-pad">
              Keine bestätigten Treffer. Grenzen oder Datenabdeckung prüfen.
            </p>
          </div>
        </template>
      </aside>
      <section v-if="tab !== 'map'" class="sheet scroll">
        <div class="line">
          <h1>{{ tab === 'rank' ? 'Rangliste' : tab === 'saved' ? 'Merkliste' : 'Ortsvergleich' }}</h1>
          <button v-if="tab !== 'compare'" class="control" @click="tab = 'compare'">
            Vergleich ({{ compared.length }}/3)
          </button>
          <NuxtLink v-else-if="compared.length" class="control" :to="'/compare?ars=' + compared.join(',')"
            >Klassischer Vergleich ↗</NuxtLink
          >
        </div>
        <p class="hint">
          {{
            tab === 'rank'
              ? fmt(matches.length) + ' passende Gemeinden · Spaltenüberschrift zum Sortieren wählen.'
              : tab === 'saved'
                ? 'Orte und Notizen bleiben in diesem Browser gespeichert.'
                : 'Bis zu drei Orte in der Rangliste, Merkliste oder Karte auswählen.'
          }}
        </p>
        <div class="table-scroll" v-if="tab === 'compare' && comparison.length">
          <table>
            <thead>
              <tr>
                <th>Kennzahl</th>
                <th v-for="t in comparison" :key="t.ars">
                  <NuxtLink :to="{query: {...route.query, ort:t.slug}}">{{ t.name }}</NuxtLink><button
                    :aria-label="t.name + ' entfernen'"
                    @click="compare(t.ars)"
                  >
                    ×
                  </button>
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="profile.advanced">
                <td>Profil · Datenabdeckung</td>
                <td v-for="t in comparison" :key="t.ars">
                  {{ statusText[t.status] }} · {{ fmt(t.coverage) }} %
                </td>
              </tr>
              <template v-if="profile.advanced"
                ><tr v-for="(g, i) in groups" :key="g.name">
                  <td>{{ g.name }} · Punkte</td>
                  <td v-for="t in comparison" :key="t.ars">{{ fmt(t.groupScores?.[i]) }}</td>
                </tr></template
              >
              <tr v-for="k in columns" :key="k">
                <td>
                  {{ metrics[k][0] }}<small>{{ metrics[k][2] }}</small>
                </td>
                <td v-for="t in comparison" :key="t.ars">{{ display(t[k], metrics[k][1]) }}</td>
              </tr>
              <tr v-for="c in recommendationCategories" :key="c.key">
                <td>{{ c.label }}</td>
                <td v-for="t in comparison" :key="t.ars">{{ fmt(t.categories[c.key]) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <template v-if="tab !== 'compare'">
          <div class="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Ort</th>
                  <th v-if="tab === 'saved'">Notiz</th>
                  <th v-for="k in columns" :key="k">
                    <button @click="sortBy(k)">
                      {{ metrics[k][0] }} {{ sort === k ? (descending ? '↓' : '↑') : '' }}</button
                    ><small>{{ metrics[k][1] }}</small>
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="t in ordered.slice(0, limit)" :key="t.ars">
                  <td>
                    <div class="actions">
                      <button
                        class="bookmark"
                        :aria-label="t.name + ' merken'"
                        :aria-pressed="saved.includes(t.ars)"
                        @click="save(t.ars)"
                      >
                        <DeskIcon name="save" />
                      </button>
                      <input
                        type="checkbox"
                        :aria-label="t.name + ' vergleichen'"
                        :checked="compared.includes(t.ars)"
                        :disabled="compared.length >= 3 && !compared.includes(t.ars)"
                        @change="compare(t.ars)"
                      />
                      <NuxtLink :to="{query: {...route.query, ort:t.slug}}">{{ t.name }}</NuxtLink>
                    </div>
                    <small
                      >{{ t.district || stateName(t.ars.slice(0, 2)) }} · {{ statusText[t.status] }}
                      <template v-if="profile.advanced">· {{ fmt(t.coverage) }} % Daten</template></small
                    >
                  </td>
                  <td v-if="tab === 'saved'">
                    <input
                      v-model="notes[t.ars]"
                      :aria-label="'Notiz ' + t.name"
                      placeholder="Notiz hinzufügen"
                    />
                  </td>
                  <td v-for="k in columns" :key="k">{{ display(t[k]) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <button v-if="ordered.length > limit" class="control" @click="limit += 75">Weitere anzeigen</button>
          <p class="hint">
            Lesezeichen zum Merken · Kästchen für den Vergleich · Preisbänder sortiert nach Untergrenze ·
            Trends 2020–2024
          </p>
        </template>
      </section>
    </div>
    <TownProfileDialog v-if="typeof route.query.ort === 'string'" :slug="route.query.ort" @close="closeProfile"><TownMethod :town="raw.find(t => t.slug === route.query.ort || t.ars === route.query.ort)" :profile="profile" /></TownProfileDialog>
    <footer>
      <span role="status">{{
        busy
          ? 'Daten werden geladen …'
          : fmt(scoped.length) + ' Gemeinden · ' + (areaName)
      }}</span><span>{{ notice }}</span
      ><NuxtLink to="/methodik">Methodik & Quellen</NuxtLink>
    </footer>
  </div>
</template>
<script setup lang="ts">
import { germanStates,selectedStateCodes,stateSelectionName } from '~/composables/useGermanStates'
import {
  buildPreferenceQuery,
  parsePreferenceQuery,
  activeFilterTags,
  type FinderPreferences,
} from '~/composables/usePreferenceQuery'
import { recommendationCategories } from '~/utils/recommendationConfig'
import {
  metrics,
  keys,
  fmt,
  display,
  value,
  markets,
  limits,
  filtered,
  statusText,
  type MapMetric,
  type Row,
  type Town,
} from '~/utils/explore'
import type { HistoryData } from '~/utils/marketTrend'
import type { Site, Directory } from '~/utils/universities'
import { assess, plan, decode, encode, groups, lower, ids, type Profile, type Detail } from '~/utils/detailed'
import '~/assets/css/explore.css'
useHead({ title: 'Wohnortkompass · Deutschland' })
const desktop = useRuntimeConfig().public.desktop
const route = useRoute(),
  router = useRouter(),
  { apiFetch } = useApi()
function closeProfile() {
  const {ort, ...query} = route.query
  const previous = window.history.state?.back
  if (typeof previous === 'string' && previous.startsWith('/finder') && !new URL(previous, location.origin).searchParams.has('ort')) router.back()
  else router.replace({path:'/finder', query})
}
const tabs = [
  { id: 'map', name: 'Karte', icon: 'map' },
  { id: 'rank', name: 'Rangliste', icon: 'list' },
  { id: 'compare', name: 'Vergleich', icon: 'compare' },
  { id: 'saved', name: 'Merkliste', icon: 'save' },
] as const
const tab = ref<string>('map'),
  left = ref(true),
  right = ref(true),
  mobile = ref(''),
  layers = ref(false)
const mapKeys: MapMetric[] = ['score', ...keys.filter((k) => k !== 'score')]
const metric = ref<MapMetric>('score'),
  search = ref(''),
  selection = ref(''),
  notice = ref(''),
  error = ref(''),
  busy = ref(true)
const priceKeys = ['house', 'land', 'trend', 'landTrend'] as const,
  localKeys = keys.filter((k) => !['score', ...priceKeys].includes(k))
const amenities = [
  ['childcare', 'Kitas'],
  ['school', 'Schulen'],
  ['hospital', 'Krankenhäuser'],
]
const enabled = ref<string[]>([]),
  counts = ref<Record<string, number>>({}),
  floodDepth = ref(route.query.flood === 'hq100-bw'),
  universities = ref(false),
  airports = ref(false)
const sites = ref<Site[]>([]),
  universityData = shallowRef<Directory>(),
  marketOpen = ref(false),
  uniOpen = ref(false)
const map = ref<{ fit: () => void; focus: () => void }>()
const prefs = ref(parsePreferenceQuery(route.query)),
  caps = ref({ ...limits })
const profile = shallowRef(decode(route.query.detail, !('climate' in route.query)))
for (const k of Object.keys(limits) as (keyof typeof limits)[]) {
  const v = route.query['limit_' + k]
  if (typeof v === 'string' && Number.isFinite(+v) && +v >= 0) caps.value[k] = +v
}
profile.value.rules.house.limit = caps.value.house
profile.value.rules.land.limit = caps.value.land
const states=ref(selectedStateCodes(route.query.states ?? prefs.value.state_code))
const areaName=computed(()=>stateSelectionName(states.value))
const inArea=(ars:string)=>!states.value.length || states.value.includes(ars.slice(0,2))
const stateName = (code: string) => germanStates.find((s) => s.code === code)?.name || code
const filterCount = computed(() =>
  profile.value.advanced
    ? profile.value.minimums.filter((x) => x != null).length +
      ids.filter((k) => profile.value.rules[k].limit != null).length +
      [prefs.value.population_min, prefs.value.population_max, caps.value.score].filter((v) => v != null)
        .length
    : activeFilterTags({...prefs.value,state_code:null}, areaName.value).length +
      Object.values(caps.value).filter((v) => v != null).length,
)
const raw = shallowRef<Town[]>([])
let ticket = 0
async function reload() {
  const id = ++ticket
  busy.value = true
  error.value = ''
  try {
    const [rows, h] = await Promise.all([
      apiFetch<Row[]>('/explore', { method: 'POST', body: { ...prefs.value, state_code: null } }),
      $fetch<HistoryData>('/market-history.json'),
    ])
    if (id !== ticket) return
    const areas = markets(h)
    raw.value = rows.map((t) => ({
      ...t,
      air: t.categories.air ?? null,
      climate: t.categories.climate ?? null,
      safety: t.categories.safety ?? null,
      oepnv: t.categories.oepnv ?? null,
      ...(areas.get(t.ars === '06415000' ? '06435' : t.ars.slice(0, 5)) || {
        house: null,
        land: null,
        trend: null,
        landTrend: null,
        areas: 0,
      }),
    }))
  } catch {
    if (id === ticket) {
      raw.value = []
      error.value = 'Daten konnten nicht geladen werden.'
    }
  } finally {
    if (id === ticket) busy.value = false
  }
}
const items = computed(() => plan(profile.value))
function geography(t: Town) {
  const p = prefs.value
  if (p.university_mode === 'host') return t.university_host
  if (p.university_mode === 'radius') return t.uni != null && t.uni <= (p.university_km ?? 30)
  return true
}
const geographicFilter = computed(() => ['host', 'radius'].includes(prefs.value.university_mode ?? ''))
const universityPlaces = computed(() => raw.value.filter(t => inArea(t.ars) && geography(t)))
const rows = computed<Town[]>(() => {
  const available = raw.value.filter(geography)
  if (!profile.value.advanced) return available.map((t) => filtered(t, caps.value))
  const p = profile.value,
    f = prefs.value,
    list = items.value,
    min = caps.value.score
  return available.map((t) => assess(t, p, f, list, undefined, min, (k) => metrics[k][0]))
})
const breakdown = computed(() => {
  const parts: Detail[] = []
  if (selected.value) assess(selected.value, profile.value, prefs.value, items.value, parts)
  return groups
    .map((g, i) => ({
      name: g.name,
      entries: parts.filter((x) => g.keys.includes(x.key)),
      score: selected.value?.groupScores?.[i],
      weight: profile.value.groups[i],
    }))
    .filter((g) => g.entries.length)
})
const highlights = computed(() => {
  const list = breakdown.value.flatMap((g) => g.entries).filter((x) => x.weight)
  const names = (xs: Detail[]) => xs.map((x) => metrics[x.key][0]).join(', ')
  const known = list.filter((x) => x.points != null).sort((a, b) => a.points! - b.points!)
  return {
    best: names(known.slice(-2).reverse()),
    weak: names(known.filter((x) => x.points! < 80).slice(0, 2)),
    missing: names(list.filter((x) => x.points == null)),
  }
})
const byId = computed(() => new Map(rows.value.map((t) => [t.ars, t])))
const selected = computed(() => byId.value.get(selection.value) || null)
const scoped = computed(() => rows.value.filter((t) => inArea(t.ars)))
const matches = computed(() =>
  scoped.value
    .filter((t) => t.status === 'matched')
    .sort((a, b) => (b.score ?? -1) - (a.score ?? -1) || a.name.localeCompare(b.name, 'de')),
)
const failed = computed(() => scoped.value.filter((t) => t.status === 'failed').length)
const percent = (n: number) => (100 * n) / (scoped.value.length || 1) + '%'
const hasThreshold = computed(() =>
  profile.value.advanced
    ? filterCount.value > 0
    : Object.values(caps.value).some((x) => x != null) ||
      Object.entries(prefs.value).some(
        ([k, v]) => v != null && k !== 'state_code' && k !== 'preset' && !k.endsWith('_weight'),
      ),
)
const summary = computed(() => {
  const groups = new Map<string, { total: number; count: number; known: number; values: number[] }>()
  for (const t of rows.value) {
    const code = t.ars.slice(0, 2)
    if (!groups.has(code)) groups.set(code, { total: 0, count: 0, known: 0, values: [] })
    const g = groups.get(code)!
    g.total++
    if (t.status !== 'unknown') g.known++
    if (t.status === 'matched') g.count++
    const v = value(t, metric.value)
    if (v != null && (metric.value !== 'score' || t.status === 'matched')) g.values.push(v)
  }
  return new Map(
    [...groups].map(([code, g]) => {
      const v = g.values.sort((a, b) => a - b),
        n = v.length
      const amount =
        metric.value === 'score' && hasThreshold.value
          ? g.known
            ? (100 * g.count) / g.known
            : null
          : n
            ? (v[Math.floor(n / 2)] + v[Math.floor((n - 1) / 2)]) / 2
            : null
      return [code, { amount, count: g.count, total: g.total, known: g.known }]
    }),
  )
})
const postal = ref<string[]>([])
watch(search, async (q) => {
  postal.value = []
  if (!/^\d{5}$/.test(q)) return
  try {
    const r = await searchPostal(q)
    if (q === search.value) postal.value = r.items.map((t) => t.ars)
  } catch {
    if (q === search.value) notice.value = 'PLZ-Suche nicht verfügbar.'
  }
})
const { searchRegionsAutocomplete: searchPostal } = useRegions()
const suggestions = computed(() => {
  const q = search.value.trim().toLocaleLowerCase('de')
  if (q.length < 2) return []
  return scoped.value
    .filter((t) => postal.value.includes(t.ars) || t.ars.startsWith(q) || t.name.toLowerCase().includes(q))
    .sort(
      (a, b) =>
        Number(postal.value.includes(b.ars)) - Number(postal.value.includes(a.ars)) ||
        Number(b.name.toLowerCase() === q) - Number(a.name.toLowerCase() === q) ||
        (b.pop || 0) - (a.pop || 0),
    )
    .slice(0, 8)
})
function hideSearch() {
  setTimeout(() => {
    search.value = ''
  }, 160)
}
function narrow() {
  return window.matchMedia('(max-width: 900px)').matches
}
function toggle(side: string) {
  if (narrow()) mobile.value = mobile.value === side ? '' : side
  else if (side === 'left') left.value = !left.value
  else right.value = !right.value
}
function scope(code: string) {
  selection.value = ''
  sites.value = []
  states.value=code?[code]:[]
  mobile.value = ''
}
function apply(p: FinderPreferences, l: typeof limits, d: Profile,codes:string[]) {
  // Detailed scoring runs locally. Only a changed university subset needs new distances.
  const previous = prefs.value
  const reuse =
    d.advanced &&
    !busy.value &&
    !error.value &&
    previous.university_field === p.university_field &&
    previous.university_kind === p.university_kind &&
    previous.university_top === p.university_top
  profile.value = d
  states.value=codes
  if (!inArea(selection.value)) selection.value = ''
  prefs.value = {...p,state_code:null}
  caps.value = l
  sites.value = []
  mobile.value = ''
  limit.value = 75
  if (!reuse) reload()
}
watch(tab, async (v) => {
  if (v === 'map') {
    await nextTick()
    if (selected.value) map.value?.focus()
    else map.value?.fit()
  }
})
function pick(id: string) {
  search.value = ''
  sites.value = []
  layers.value = false
  tab.value = 'map'
  right.value = true
  if (!states.value.length || !inArea(id)) states.value=[id.slice(0,2)]
  selection.value = id
  mobile.value = narrow() ? 'right' : ''
  nextTick(() => map.value?.focus())
}
async function showSites(group: Site[]) {
  universityData.value ??= await apiFetch<Directory>('/universities')
  sites.value = group
  right.value = true
  mobile.value = narrow() ? 'right' : ''
}
watch(universities, (on) => {
  if (!on) sites.value = []
})
const saved = ref<string[]>([]),
  compared = ref<string[]>([]),
  notes = ref<Record<string, string>>({})
const comparison = computed(() =>
  compared.value.map((id) => byId.value.get(id)).filter((t): t is Town => !!t),
)
function save(id: string) {
  saved.value = saved.value.includes(id) ? saved.value.filter((x) => x !== id) : [...saved.value, id]
  notice.value = saved.value.includes(id) ? 'Ort gemerkt' : 'Aus Merkliste entfernt'
}
function compare(id: string) {
  if (compared.value.includes(id)) compared.value = compared.value.filter((x) => x !== id)
  else if (compared.value.length < 3) compared.value.push(id)
  else {
    notice.value = 'Maximal drei Orte. Im Vergleich einen entfernen.'
    return
  }
  notice.value = compared.value.length + ' von 3 Orten im Vergleich'
}
const columns = computed(() =>
  Array.from(
    new Set<MapMetric>([
      'score',
      ...(profile.value.advanced ? items.value.map((x) => x.key) : []),
      ...priceKeys,
      ...keys,
    ]),
  ),
)
const sort = ref<MapMetric>('score'),
  descending = ref(true),
  limit = ref(75)
function sortBy(k: MapMetric) {
  descending.value = sort.value === k ? !descending.value : !ids.some((id) => id === k && lower(id))
  sort.value = k
  limit.value = 75
}
const ordered = computed(() => {
  const list =
    tab.value === 'saved' ? rows.value.filter((t) => saved.value.includes(t.ars)) : [...matches.value]
  return list.sort((a, b) => {
    const x = value(a, sort.value),
      y = value(b, sort.value)
    return x == null ? Number(y != null) : y == null ? -1 : (x - y) * (descending.value ? -1 : 1)
  })
})
let hydrated = false
const storage = 'wohnort.workspace.v1'
onMounted(() => {
  try {
    const data = JSON.parse(localStorage.getItem(storage) || '{}')
    saved.value = data.saved || []
    notes.value = data.notes || {}
    compared.value = data.compared || []
  } catch {
    notice.value = 'Merkliste konnte nicht geladen werden.'
  }
  if (keys.includes(route.query.layer as MapMetric)) metric.value = route.query.layer as MapMetric
  if (tabs.some((t) => t.id === route.query.view)) tab.value = String(route.query.view)
  if (typeof route.query.place === 'string' && inArea(route.query.place))
    selection.value = route.query.place
  hydrated = true
  reload()
})
watch(
  [saved, notes, compared],
  () => {
    if (!hydrated) return
    try {
      localStorage.setItem(
        storage,
        JSON.stringify({ saved: saved.value, notes: notes.value, compared: compared.value }),
      )
    } catch {
      notice.value = 'Speichern im Browser fehlgeschlagen.'
    }
  },
  { deep: true, flush: 'sync' },
)
watch(
  [prefs, caps, metric, tab, selection, profile,states,floodDepth],
  () => {
    if (route.path !== '/finder') return
    const query = buildPreferenceQuery({...prefs.value,state_code:states.value.length===1?states.value[0]:null})
    if(states.value.length>1)query.states=states.value.join(',')
    for (const [k, v] of Object.entries(caps.value)) if (v != null) query['limit_' + k] = String(v)
    query.detail = encode(profile.value)
    if (metric.value !== 'score') query.layer = metric.value
    if (tab.value !== 'map') query.view = tab.value
    if (floodDepth.value) query.flood = 'hq100-bw'
    if (typeof route.query.ort === 'string') query.ort = route.query.ort
    if (selection.value) query.place = selection.value
    router.replace({ query })
  },
  { deep: true },
)
</script>
