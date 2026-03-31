<template>
  <div class="flex gap-4 mb-6 flex-wrap">
    <slot />
    <n-button type="primary" @click="handleSearch">搜索</n-button>
    <n-button @click="handleReset">重置</n-button>
  </div>
</template>

<script setup lang="ts">
const emit = defineEmits<{
  search: []
  reset: []
}>()

function handleSearch() {
  emit('search')
}

function handleReset() {
  emit('reset')
}
</script>
