<template>
  <n-card>
    <template #header>
      <slot name="header" />
    </template>
    
    <n-data-table
      :columns="columns"
      :data="data"
      :loading="loading"
      :pagination="paginationConfig"
      striped
      remote
      @update:page="handlePageChange"
      @update:page-size="handlePageSizeChange"
    />
  </n-card>
</template>

<script setup lang="ts" generic="T extends { id: number }">
import { computed } from 'vue'
import type { DataTableColumns } from 'naive-ui'

interface Props {
  columns: DataTableColumns<T>
  data: T[]
  loading?: boolean
  total: number
  page?: number
  pageSize?: number
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
  page: 1,
  pageSize: 20
})

const emit = defineEmits<{
  'update:page': [page: number]
  'update:pageSize': [pageSize: number]
}>()

const paginationConfig = computed(() => ({
  page: props.page,
  pageSize: props.pageSize,
  pageSizes: [10, 20, 50, 100],
  showSizePicker: true,
  itemCount: props.total,
  pageCount: Math.ceil(props.total / props.pageSize) || 1
}))

function handlePageChange(page: number) {
  emit('update:page', page)
}

function handlePageSizeChange(pageSize: number) {
  emit('update:pageSize', pageSize)
}
</script>
