<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import {
  LayoutDashboard,
  Home,
  ClipboardList,
  Package,
  ShoppingCart,
  Wallet,
  BarChart3,
  Grid,
  Settings,
  BookOpen,
  PlaySquare,
  Crown,
  PenLine
} from 'lucide-vue-next'

const emit = defineEmits(['navigate'])
const route = useRoute()
const router = useRouter()
const store = useFarmStore()

const openMenus = ref({
  daily: false,
  inventory: false
})

function toggleMenu(key) {
  openMenus.value[key] = !openMenus.value[key]
}

function go(path) {
  router.push(path)
  emit('navigate')
}

const categoryCounts = computed(() => {
  const map = {}
  for (const p of store.products) {
    map[p.categoryCode] = (map[p.categoryCode] || 0) + 1
  }
  return map
})

const dailySubItems = [
  { label: 'Ghi cám', path: '/daily/meal' },
  { label: 'Ghi công việc', path: '/daily/todo' },
  { label: 'Theo dõi vật nuôi', path: '/daily/health' },
  { label: 'Theo dõi môi trường', path: '/daily/environment' }
]
</script>

<template>
  <div class="secondary-sidebar">
    <!-- Top Brand Logo Bar (#f1f3f9, 60px) with tiny bottom-right Sửa link -->
    <div class="secondary-sidebar-bar">
      <a href="javascript:void(0)" class="logo-box" @click.prevent="go('/dashboard')">
        <span class="logo-mark">F</span>
        <span class="logo-wordmark">Farm<span>OS</span></span>
      </a>
      <a href="javascript:void(0)" class="btnEdit" @click.prevent="go('/settings')">
        <PenLine :size="9" /> Sửa
      </a>
    </div>

    <!-- Clean Accordion Menu (26px circular icons, grayscale -> vivid on active/hover) -->
    <div class="secondary-sidebar-menu">
      <ul class="accordion-menu">
        <li>
          <a href="javascript:void(0)" :class="{ active: route.path === '/dashboard' }" @click.prevent="go('/dashboard')">
            <span class="menu-circle-icon" style="background: #019788"><LayoutDashboard :size="13" /></span>
            <span class="menu-label">Bảng tin</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/areas') }" @click.prevent="go('/areas')">
            <span class="menu-circle-icon" style="background: #2196f3"><Home :size="13" /></span>
            <span class="menu-label">Khu nuôi</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/daily') }" @click.prevent="toggleMenu('daily')">
            <span class="menu-circle-icon" style="background: #8bc34a"><ClipboardList :size="13" /></span>
            <span class="menu-label">Ghi nhật ký</span>
          </a>
          <ul v-if="openMenus.daily || route.path.startsWith('/daily')" class="sub-menu">
            <li v-for="item in dailySubItems" :key="item.path">
              <a href="javascript:void(0)" :class="{ active: route.path === item.path }" @click.prevent="go(item.path)">
                <span>{{ item.label }}</span>
              </a>
            </li>
          </ul>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/inventory') }" @click.prevent="toggleMenu('inventory')">
            <span class="menu-circle-icon" style="background: #795548"><Package :size="13" /></span>
            <span class="menu-label">Kho hàng hóa</span>
          </a>
          <ul v-if="openMenus.inventory || route.path.startsWith('/inventory')" class="sub-menu">
            <li v-for="cat in store.inventoryCategories" :key="cat.code">
              <a
                href="javascript:void(0)"
                :class="{ active: route.path === '/inventory/' + cat.code }"
                @click.prevent="go('/inventory/' + cat.code)"
              >
                <span>{{ cat.name }}({{ categoryCounts[cat.code] || 0 }})</span>
              </a>
            </li>
          </ul>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/orders') }" @click.prevent="go('/orders')">
            <span class="menu-circle-icon" style="background: #4caf50"><ShoppingCart :size="13" /></span>
            <span class="menu-label">Quản lý bán hàng</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/cashflow') }" @click.prevent="go('/cashflow')">
            <span class="menu-circle-icon" style="background: #ffc107"><Wallet :size="13" /></span>
            <span class="menu-label">Sổ quỹ</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/reports') }" @click.prevent="go('/reports')">
            <span class="menu-circle-icon" style="background: #673ab7"><BarChart3 :size="13" /></span>
            <span class="menu-label">Báo cáo</span>
          </a>
          <div class="menu-divider" />
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/apps') }" @click.prevent="go('/apps')">
            <span class="menu-circle-icon" style="background: #e91e63"><Grid :size="13" /></span>
            <span class="menu-label">Ứng dụng</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" :class="{ active: route.path.startsWith('/settings') }" @click.prevent="go('/settings')">
            <span class="menu-circle-icon" style="background: #607d8b"><Settings :size="13" /></span>
            <span class="menu-label">Thiết lập chung</span>
          </a>
        </li>

        <li class="menu-divider" />

        <li>
          <a href="javascript:void(0)" @click.prevent="go('/dashboard')">
            <PlaySquare :size="15" class="menu-plain-icon" style="color: #dc2626" />
            <span class="menu-label">Video hướng dẫn</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" @click.prevent="go('/reports')">
            <BookOpen :size="15" class="menu-plain-icon" />
            <span class="menu-label">Tài liệu hướng dẫn</span>
          </a>
        </li>

        <li>
          <a href="javascript:void(0)" @click.prevent="go('/settings')">
            <Crown :size="15" class="menu-plain-icon" style="color: #f59e0b" />
            <span class="menu-label">
              <span class="badge badge-soft-warning">{{ store.farm.plan }}</span>
            </span>
          </a>
        </li>
      </ul>
    </div>
  </div>
</template>
