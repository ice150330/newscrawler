import { defineConfig, presetUno, presetIcons, presetAttributify, transformerDirectives } from 'unocss';

export default defineConfig({
  presets: [
    presetUno(),
    presetIcons({
      collections: {
        ep: () => import('@iconify-json/ep/icons.json').then(i => i.default),
      },
      extraProperties: {
        'display': 'inline-block',
        'vertical-align': 'middle'
      }
    }),
    presetAttributify()
  ],
  transformers: [transformerDirectives()],
  shortcuts: {
    // 布局
    'flex-center': 'flex items-center justify-center',
    'flex-between': 'flex items-center justify-between',
    'flex-col': 'flex flex-col',
    
    // 卡片
    'card': 'bg-white rounded-lg shadow-sm',
    'card-shadow': 'shadow-sm hover:shadow-md transition-shadow',
    
    // 文本
    'text-primary': 'text-blue-600',
    'text-success': 'text-green-600',
    'text-warning': 'text-yellow-600',
    'text-danger': 'text-red-600',
    
    // 按钮
    'btn-primary': 'bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700',
  },
  theme: {
    colors: {
      primary: '#1890ff',
      success: '#52c41a',
      warning: '#faad14',
      danger: '#f5222d',
      info: '#1890ff',
    }
  }
});
