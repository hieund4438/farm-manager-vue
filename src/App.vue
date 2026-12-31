<script setup>
import { ref, onMounted } from 'vue'
import { useFarmStore } from '@/stores/farm'
import AppSidebar from '@/components/AppSidebar.vue'
import AppHeader from '@/components/AppHeader.vue'
import ChatAiWidget from '@/components/ChatAiWidget.vue'
import { CheckCircle2, AlertTriangle, RefreshCw } from 'lucide-vue-next'

const store = useFarmStore()
const isCollapsed = ref(false)
const mobileOpen = ref(false)

onMounted(() => {
  store.fetchBootstrap()
})
</script>

<template>
  <div
    class="page-container"
    :class="{ 'collapsed-sidebar': isCollapsed, 'mobile-open': mobileOpen }"
  >
    <div class="mobile-backdrop" @click="mobileOpen = false" />

    <AppSidebar @navigate="mobileOpen = false" />

    <div class="page-content">
      <AppHeader
        @toggle-sidebar="isCollapsed = !isCollapsed"
        @toggle-mobile="mobileOpen = !mobileOpen"
      />

      <div class="page-inner">
        <!-- Backend connection warning -->
        <div
          v-if="store.backendError"
          class="alert alert-warning d-flex align-items-center justify-content-between mb-3"
        >
          <div class="d-flex align-items-center">
            <AlertTriangle :size="16" class="mr-2" />
            <span>{{ store.backendError }}</span>
          </div>
          <button class="btn btn-sm btn-primary" @click="store.fetchBootstrap()">
            <RefreshCw :size="13" class="mr-1" /> Thử lại
          </button>
        </div>

        <router-view />
      </div>

      <footer class="page-footer">
        <span>2026 &copy; FarmOS — Quản trị trang trại chăn nuôi (Vue 3 + Bootstrap 4)</span>
        <span>Backend: Python FastAPI + SQLite</span>
      </footer>
    </div>

    <ChatAiWidget />

    <div class="toast-stack">
      <div v-for="t in store.toasts" :key="t.id" class="toast-box">
        <CheckCircle2 :size="15" style="color: #4ade80; flex-shrink: 0" />
        <span>{{ t.message }}</span>
      </div>
    </div>
  </div>
</template>
