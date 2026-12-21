<template>
  <dialog ref="panel" aria-label="Ortsprofil" @cancel.prevent="emit('close')">
    <header><button autofocus @click="emit('close')">← Zurück zur Suche</button></header>
    <main><slot /><TownDetails :key="slug" :slug="slug" @loaded="anchor" /></main>
  </dialog>
</template>
<script setup lang="ts">
defineProps<{slug:string}>()
const emit = defineEmits<{close:[]}>()
const panel = ref<HTMLDialogElement>()
const route = useRoute()
function anchor(){
  if(route.hash) document.getElementById(route.hash.slice(1))?.scrollIntoView()
}
onMounted(()=>panel.value?.showModal())
</script>
<style scoped>
dialog{position:fixed;inset:0 0 0 auto;margin:0;height:100dvh;max-height:100dvh;width:min(760px,100%);max-width:100%;border:0;background:#f8fafb;color:#19282e}
dialog::backdrop{background:#15232b55}header{position:sticky;top:0;z-index:2;background:white;border-bottom:1px solid #ccd5da;padding:1rem}button{font-weight:600}main{padding:1rem}
</style>
