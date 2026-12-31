import { createRouter, createWebHistory } from 'vue-router'

import DashboardView from '@/views/DashboardView.vue'
import AreasView from '@/views/AreasView.vue'
import DailyLogView from '@/views/DailyLogView.vue'
import InventoryView from '@/views/InventoryView.vue'
import OrdersView from '@/views/OrdersView.vue'
import CashflowView from '@/views/CashflowView.vue'
import ReportsView from '@/views/ReportsView.vue'
import AppsView from '@/views/AppsView.vue'
import SettingsView from '@/views/SettingsView.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: DashboardView,
    meta: { title: 'Bảng tin', group: 'Tổng quan' }
  },
  {
    path: '/areas',
    name: 'areas',
    component: AreasView,
    meta: { title: 'Khu nuôi & Chuồng', group: 'Hạ tầng nuôi' }
  },
  {
    path: '/daily/:tab?',
    name: 'daily',
    component: DailyLogView,
    meta: { title: 'Ghi nhật ký chăn nuôi', group: 'Vận hành' }
  },
  {
    path: '/inventory/:category?',
    name: 'inventory',
    component: InventoryView,
    meta: { title: 'Kho hàng hóa', group: 'Kho & Vật tư' }
  },
  {
    path: '/orders',
    name: 'orders',
    component: OrdersView,
    meta: { title: 'Bán hàng & Thu hoạch', group: 'Kinh doanh' }
  },
  {
    path: '/cashflow',
    name: 'cashflow',
    component: CashflowView,
    meta: { title: 'Sổ quỹ & Tài chính', group: 'Tài chính' }
  },
  {
    path: '/reports',
    name: 'reports',
    component: ReportsView,
    meta: { title: 'Báo cáo hạch toán', group: 'Báo cáo' }
  },
  {
    path: '/apps',
    name: 'apps',
    component: AppsView,
    meta: { title: 'Kho ứng dụng', group: 'Hệ thống' }
  },
  {
    path: '/settings',
    name: 'settings',
    component: SettingsView,
    meta: { title: 'Thiết lập chung', group: 'Hệ thống' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
