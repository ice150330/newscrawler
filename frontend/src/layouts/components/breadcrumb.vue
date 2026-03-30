<template>
  <n-breadcrumb>
    <n-breadcrumb-item @click="$router.push('/')">
      <icon-ep:home class="mr-1" />
      首页
    </n-breadcrumb-item>
    <n-breadcrumb-item v-if="route.meta.title">
      {{ route.meta.title }}
    </n-breadcrumb-item>
  </n-breadcrumb>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router';

const route = useRoute();
</script>
