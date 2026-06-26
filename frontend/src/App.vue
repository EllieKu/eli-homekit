<script setup lang="ts">
import { RouterView, RouterLink } from 'vue-router'
</script>

<template>
  <div class="flex flex-col min-h-screen">
    <RouterView class="flex-1 pb-16" />

    <!-- 底部導覽列 -->
    <nav class="fixed bottom-0 inset-x-0 bg-white border-t border-gray-100 flex">
      <RouterLink
        to="/"
        class="flex-1 flex flex-col items-center py-3 text-xs transition-colors"
        :class="$route.path === '/' ? 'text-yellow-500' : 'text-gray-400'"
      >
        <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 mb-1" viewBox="0 0 24 24" fill="currentColor">
          <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
        </svg>
        控制面板
      </RouterLink>
      <RouterLink
        to="/automations"
        class="flex-1 flex flex-col items-center py-3 text-xs transition-colors"
        :class="$route.path === '/automations' ? 'text-indigo-500' : 'text-gray-400'"
      >
        <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 mb-1" viewBox="0 0 24 24" fill="currentColor">
          <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 14l-5-5 1.41-1.41L12 14.17l7.59-7.59L21 8l-9 9z"/>
        </svg>
        自動化
      </RouterLink>
    </nav>
  </div>
</template>
