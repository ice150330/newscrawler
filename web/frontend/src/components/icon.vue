<template>
  <span :class="iconClass" :style="iconStyle"></span>
</template>

<script setup lang="ts">
import { computed } from 'vue';

interface Props {
  icon: string;
  size?: string | number;
}

const props = withDefaults(defineProps<Props>(), {
  size: '1em'
});

const iconClass = computed(() => {
  return `iconify ${props.icon}`;
});

const iconStyle = computed(() => {
  return {
    width: typeof props.size === 'number' ? `${props.size}px` : props.size,
    height: typeof props.size === 'number' ? `${props.size}px` : props.size,
    display: 'inline-block'
  };
});
</script>
