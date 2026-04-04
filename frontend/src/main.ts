import { createApp } from 'vue';
import { createPinia } from 'pinia';
import naive from 'naive-ui';
import Icon from '@/components/icon.vue';
import App from './App.vue';
import router from './router';
import 'uno.css';
import './styles/global.css';

// 引入 ECharts 及扩展
import * as echarts from 'echarts';
import 'echarts-wordcloud';

// 全局注册 echarts
(window as any).echarts = echarts;

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
app.use(router);
app.use(naive);
app.component('Icon', Icon);

app.mount('#app');
