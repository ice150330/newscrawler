import { createApp } from 'vue';
import { createPinia } from 'pinia';
import naive from 'naive-ui';
import Icon from '@/components/icon.vue';
import App from './App.vue';
import router from './router';
import 'uno.css';
import './styles/global.css';

const app = createApp(App);
const pinia = createPinia();

app.use(pinia);
app.use(router);
app.use(naive);
app.component('Icon', Icon);

app.mount('#app');
