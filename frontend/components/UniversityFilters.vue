<template>
  <div class="block-pad">
    <label>Suchgebiet<select v-model="draft.university_mode">
      <option :value="undefined">Ohne Standortpflicht</option>
      <option value="host">Hochschule im Ort</option><option value="radius">Hochschule im Umkreis</option>
      <option v-if="draft.university_mode === 'legacy'" value="legacy">Bisheriges Näheprofil</option>
    </select></label>
    <label>Fachprofil<select v-model="draft.university_field" @change="chooseMode">
      <option :value="null">Alle Fächer</option><option v-for="f in fields" :key="f">{{ f }}</option>
    </select></label>
    <label>Hochschulart<select v-model="draft.university_kind" @change="chooseMode">
      <option :value="null">Alle Arten</option><option v-for="k in kinds" :key="k">{{ k }}</option>
    </select></label>
    <label v-if="draft.university_mode === 'radius' || (!advanced && draft.university_mode === 'legacy')">Umkreis · km Luftlinie<input v-model.number="draft.university_km" type="number" min="1" max="500" placeholder="30" /></label>
    <label>DFG-Forschungsförderungsrang bis<input v-model.number="draft.university_top" type="number" min="1" max="113" placeholder="Offen" @change="chooseMode" /></label>
    <label v-if="!advanced">Nähe gewichten · {{ draft.university_weight }}/5<input v-model.number="draft.university_weight" type="range" min="0" max="5" /></label>
    <small>Der Ortsfilter prüft den Gemeindeschlüssel des Hochschulorts. Im Umkreis gelten ohne Eingabe 30 km Luftlinie. Fachprofile sind unvollständig. Der DFG-Rang misst Forschungsförderung 2020–22.</small>
  </div>
</template>
<script setup lang="ts">
import { fields, kinds } from '~/utils/universities'
import type { FinderPreferences } from '~/composables/usePreferenceQuery'
const props = defineProps<{draft: FinderPreferences; advanced: boolean}>()
function chooseMode() {
  if (!props.draft.university_mode || props.draft.university_mode === 'legacy') props.draft.university_mode = 'host'
}
</script>
