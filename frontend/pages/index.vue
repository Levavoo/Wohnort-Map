<script setup lang="ts">
await navigateTo({ path: '/finder', query: useRoute().query }, { replace: true })
</script>
<template><NuxtLink to="/finder">Karte öffnen</NuxtLink></template>
