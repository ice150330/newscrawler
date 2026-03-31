<template>
  <n-button-group>
    <n-button
      type="primary"
      size="small"
      :disabled="!enabled"
      :loading="loading"
      @click="$emit('start')"
    >
      启动
    </n-button>
    <n-button size="small" @click="$emit('config')">配置</n-button>
    <n-button size="small" type="error" :disabled="!loading" @click="$emit('stop')">停止</n-button>
  </n-button-group>
</template>

<script setup lang="ts">
interface Props {
  enabled: boolean
  loading: boolean
}

defineProps<Props>()
defineEmits<{
  start: []
  config: []
  stop: []
}>()
</script>
