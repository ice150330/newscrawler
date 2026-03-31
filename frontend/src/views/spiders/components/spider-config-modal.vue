<template>
  <n-modal
    v-model:show="visible"
    title="爬虫配置"
    preset="card"
    style="width: 500px"
    :mask-closable="false"
  >
    <n-form
      ref="formRef"
      :model="formData"
      :rules="rules"
      label-placement="left"
      label-width="120"
    >
      <n-form-item label="爬虫名称">
        <n-input v-model:value="spiderName" disabled />
      </n-form-item>

      <n-form-item label="启用状态" path="enabled">
        <n-switch v-model:value="formData.enabled" />
        <span class="ml-2 text-gray-500">{{ formData.enabled ? '已启用' : '已禁用' }}</span>
      </n-form-item>

      <n-form-item label="更新间隔" path="update_interval">
        <n-input-number
          v-model:value="formData.update_interval"
          :min="60"
          :max="86400"
          style="width: 200px"
        >
          <template #suffix>秒</template>
        </n-input-number>
        <span class="ml-2 text-gray-500">({{ formatDuration(formData.update_interval) }})</span>
      </n-form-item>
    </n-form>

    <template #footer>
      <n-space>
        <n-button @click="handleCancel">取消</n-button>
        <n-button type="primary" :loading="saving" @click="handleSave">保存</n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import { useMessage } from 'naive-ui';

interface Props {
  show: boolean;
  spiderName: string;
  initialConfig: {
    enabled: boolean;
    update_interval: number;
  };
}

const props = defineProps<Props>();
const emit = defineEmits<{
  'update:show': [value: boolean];
  save: [name: string, config: { enabled: boolean; update_interval: number }];
}>();

const message = useMessage();
const formRef = ref();
const saving = ref(false);

const visible = computed({
  get: () => props.show,
  set: (val) => emit('update:show', val)
});

const formData = ref({
  enabled: true,
  update_interval: 300
});

const rules = {
  update_interval: {
    type: 'number',
    min: 60,
    message: '更新间隔不能少于60秒',
    trigger: ['blur', 'input']
  }
};

// 监听初始配置变化
watch(() => props.initialConfig, (newVal) => {
  if (newVal) {
    formData.value = { ...newVal };
  }
}, { immediate: true });

function formatDuration(seconds: number): string {
  if (seconds < 60) return `${seconds}秒`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}分钟`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}小时`;
  return `${Math.floor(seconds / 86400)}天`;
}

function handleCancel() {
  visible.value = false;
}

async function handleSave() {
  try {
    await formRef.value?.validate();
    saving.value = true;

    emit('save', props.spiderName, {
      enabled: formData.value.enabled,
      update_interval: formData.value.update_interval
    });

    visible.value = false;
    message.success('配置已保存');
  } catch (e) {
    console.error('表单验证失败:', e);
  } finally {
    saving.value = false;
  }
}
</script>

<style scoped>
.ml-2 {
  margin-left: 8px;
}

.text-gray-500 {
  color: #6b7280;
}
</style>
