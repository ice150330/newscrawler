<template>
  <div class="h-screen flex flex-col items-center justify-center bg-gray-50">
    <div class="text-9xl font-bold text-gray-300 mb-4">404</div>
    <div class="text-xl text-gray-500 mb-8">抱歉，您访问的页面不存在</div>
    <n-button type="primary" size="large" @click="$router.push('/')">
      返回首页
    </n-button>
  </div>
</template>
