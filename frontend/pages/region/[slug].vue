<script setup lang="ts">
const route = useRoute()
await navigateTo({path:'/finder',query:{...route.query,ort:String(route.params.slug)},hash:route.hash},{replace:true})
</script>
<template><p>Ortsprofil wird geöffnet …</p></template>
