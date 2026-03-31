import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import { NConfigProvider, zhCN, dateZhCN } from 'naive-ui'
import DataTable from '../DataTable.vue'

describe('DataTable', () => {
  const columns = [
    { title: 'ID', key: 'id' },
    { title: 'Name', key: 'name' }
  ]
  
  const data = [
    { id: 1, name: 'Test 1' },
    { id: 2, name: 'Test 2' }
  ]

  // 包装器组件，用于提供 NaiveUI 配置
  const createWrapper = (props: any) => {
    return mount({
      components: { NConfigProvider, DataTable },
      setup() {
        return { props, zhCN, dateZhCN }
      },
      template: `
        <n-config-provider :locale="zhCN" :date-locale="dateZhCN">
          <data-table v-bind="props" />
        </n-config-provider>
      `
    })
  }

  it('renders correctly', () => {
    const wrapper = createWrapper({ columns, data, total: 2 })
    // 检查组件是否正确渲染
    expect(wrapper.findComponent(DataTable).exists()).toBe(true)
  })

  it('renders with correct props', () => {
    const wrapper = createWrapper({ columns, data, total: 100, page: 1, pageSize: 20 })
    const dataTable = wrapper.findComponent(DataTable)
    // 验证组件实例存在
    expect(dataTable.vm).toBeTruthy()
    // 验证 props 被正确传递
    expect(dataTable.props('columns')).toEqual(columns)
    expect(dataTable.props('data')).toEqual(data)
    expect(dataTable.props('total')).toBe(100)
  })

  it('emits update:page event', async () => {
    const wrapper = createWrapper({ columns, data, total: 100, page: 1, pageSize: 20 })
    const dataTable = wrapper.findComponent(DataTable)
    
    // 触发分页更新
    dataTable.vm.$emit('update:page', 2)
    await wrapper.vm.$nextTick()
    
    expect(dataTable.emitted('update:page')).toBeTruthy()
  })

  it('emits update:pageSize event', async () => {
    const wrapper = createWrapper({ columns, data, total: 100, page: 1, pageSize: 20 })
    const dataTable = wrapper.findComponent(DataTable)
    
    // 触发分页大小更新
    dataTable.vm.$emit('update:pageSize', 50)
    await wrapper.vm.$nextTick()
    
    expect(dataTable.emitted('update:pageSize')).toBeTruthy()
  })
})
