import { defineStore } from 'pinia'
import { farmApi } from '@/api/client'

export const useFarmStore = defineStore('farm', {
  state: () => ({
    loaded: false,
    loading: false,
    backendError: null,
    farm: {
      name: 'Nguyễn Đức Hiếu',
      domain: 'nguyenduchieu',
      owner: 'Hiếu Nguyễn',
      phone: '0393329268',
      type: 'poultry',
      plan: 'Gói Tiêu chuẩn',
      theme: 'teal',
      showOnboarding: true
    },
    onboardingSteps: [],
    areas: [],
    ponds: [],
    inventoryCategories: [],
    products: [],
    stockMovements: [],
    mealLogs: [],
    todoLogs: [],
    healthLogs: [],
    envLogs: [],
    orders: [],
    cashflows: [],
    addons: [],
    notifications: [],
    seasonTrend: [],
    toasts: []
  }),

  getters: {
    activePonds: (state) => state.ponds.filter((p) => p.status === 'active' && p.season),

    totalCurrentAnimals() {
      return this.activePonds.reduce((sum, p) => sum + p.season.currentQty, 0)
    },

    totalFeedConsumedKg() {
      return this.activePonds.reduce((sum, p) => sum + p.season.feedConsumedKg, 0)
    },

    totalDeadQty() {
      return this.activePonds.reduce((sum, p) => sum + p.season.deadQty, 0)
    },

    totalInitialQty() {
      return this.activePonds.reduce((sum, p) => sum + p.season.initialQty, 0)
    },

    totalSeasonCost() {
      return this.activePonds.reduce((sum, p) => {
        const s = p.season
        return sum + s.seedCost + s.feedCost + s.medicineCost + s.otherCost
      }, 0)
    },

    totalRevenue: (state) => state.orders.reduce((sum, o) => sum + o.totalAmount, 0),

    lowStockProducts: (state) =>
      state.products.filter((p) => p.minStock > 0 && p.stock <= p.minStock),

    unreadNotifications: (state) => state.notifications.filter((n) => !n.read).length,

    pondMetrics() {
      return this.activePonds.map((p) => {
        const s = p.season
        const area = this.areas.find((a) => a.id === p.areaId)
        const totalBiomassKg = s.currentQty * s.avgWeightKg
        const fcr = totalBiomassKg > 0 ? +(s.feedConsumedKg / totalBiomassKg).toFixed(2) : 0
        const survivalRate = s.initialQty > 0 ? +((s.currentQty / s.initialQty) * 100).toFixed(1) : 100
        const totalCost = s.seedCost + s.feedCost + s.medicineCost + s.otherCost
        const costPerKg = totalBiomassKg > 0 ? Math.round(totalCost / totalBiomassKg) : 0
        const estPricePerKg = s.breed.includes('Ri') ? 78000 : s.breed.includes('Vịt') ? 49000 : 54000
        const estRevenue = Math.round(totalBiomassKg * estPricePerKg) + (s.revenue || 0)
        const estProfit = estRevenue - totalCost
        const progressPct = Math.min(100, Math.round((s.ageDays / s.targetDays) * 100))

        return {
          pond: p,
          areaName: area ? area.name : '',
          season: s,
          totalBiomassKg: Math.round(totalBiomassKg),
          fcr,
          survivalRate,
          totalCost,
          costPerKg,
          estRevenue,
          estProfit,
          progressPct,
          daysLeft: Math.max(0, s.targetDays - s.ageDays)
        }
      })
    },

    totalBiomassKg() {
      return this.pondMetrics.reduce((s, m) => s + m.totalBiomassKg, 0)
    },

    averageFcr() {
      const totalKg = this.totalBiomassKg
      return totalKg > 0 ? +(this.totalFeedConsumedKg / totalKg).toFixed(2) : 0
    },

    lossRatePct() {
      return this.totalInitialQty > 0
        ? +((this.totalDeadQty / this.totalInitialQty) * 100).toFixed(2)
        : 0
    },

    forecast30Qty() {
      return this.pondMetrics
        .filter((m) => m.daysLeft <= 30)
        .reduce((s, m) => s + m.season.currentQty, 0)
    },

    costBreakdown() {
      const totals = { seed: 0, feed: 0, medicine: 0, other: 0 }
      for (const p of this.activePonds) {
        totals.seed += p.season.seedCost
        totals.feed += p.season.feedCost
        totals.medicine += p.season.medicineCost
        totals.other += p.season.otherCost
      }
      const grand = totals.seed + totals.feed + totals.medicine + totals.other || 1
      return [
        { key: 'feed', label: 'Thức ăn / Cám', value: totals.feed, pct: Math.round((totals.feed / grand) * 100), color: '#019788' },
        { key: 'seed', label: 'Con giống', value: totals.seed, pct: Math.round((totals.seed / grand) * 100), color: '#4797ff' },
        { key: 'other', label: 'Điện, nước & Nhân công', value: totals.other, pct: Math.round((totals.other / grand) * 100), color: '#edcc3d' },
        { key: 'medicine', label: 'Thuốc & Vắc-xin', value: totals.medicine, pct: Math.round((totals.medicine / grand) * 100), color: '#ef5160' }
      ]
    },

    cashflowSummary: (state) => {
      const income = state.cashflows.filter((c) => c.type === 'income').reduce((s, c) => s + c.amount, 0)
      const expense = state.cashflows.filter((c) => c.type === 'expense').reduce((s, c) => s + c.amount, 0)
      const receivable = state.orders.reduce((s, o) => s + Math.max(0, o.totalAmount - o.paidAmount), 0)
      return { income, expense, balance: income - expense, receivable }
    },

    topProductsUsed: (state) => {
      const map = {}
      for (const m of state.mealLogs) {
        if (!map[m.productId]) {
          map[m.productId] = { name: m.productName, qty: 0, cost: 0, unit: 'Kg' }
        }
        map[m.productId].qty += m.totalKg
        map[m.productId].cost += m.cost
      }
      return Object.values(map).sort((a, b) => b.cost - a.cost)
    }
  },

  actions: {
    applyState(data) {
      if (!data) return
      const keys = [
        'farm',
        'onboardingSteps',
        'areas',
        'ponds',
        'inventoryCategories',
        'products',
        'stockMovements',
        'mealLogs',
        'todoLogs',
        'healthLogs',
        'envLogs',
        'orders',
        'cashflows',
        'addons',
        'notifications',
        'seasonTrend'
      ]
      for (const k of keys) {
        if (data[k] !== undefined) this[k] = data[k]
      }
      this.applyThemeDom(this.farm.theme)
    },

    applyThemeDom(theme) {
      document.documentElement.setAttribute('data-theme', !theme || theme === 'teal' ? '' : theme)
    },

    notify(message, variant = 'success') {
      const id = Date.now() + Math.random()
      this.toasts.push({ id, message, variant })
      setTimeout(() => {
        this.toasts = this.toasts.filter((t) => t.id !== id)
      }, 3200)
    },

    async fetchBootstrap() {
      this.loading = true
      this.backendError = null
      try {
        const data = await farmApi.bootstrap()
        this.applyState(data)
        this.loaded = true
      } catch (err) {
        this.backendError = 'Không kết nối được Python Backend (http://127.0.0.1:8000). Hãy chạy ./start.sh hoặc uvicorn.'
        console.error(err)
      } finally {
        this.loading = false
      }
    },

    async setTheme(theme) {
      this.farm.theme = theme
      this.applyThemeDom(theme)
      try {
        await farmApi.changeTheme(theme)
      } catch {
        // ignore if offline
      }
    },

    async dismissOnboarding() {
      this.farm.showOnboarding = false
      try {
        await farmApi.dismissOnboarding()
      } catch {
        // ignore
      }
    },

    async markAllNotificationsRead() {
      const res = await farmApi.readAllNotifications()
      this.applyState(res.state)
    },

    async addArea(payload) {
      const res = await farmApi.storeArea(payload)
      this.applyState(res.state)
      this.notify(`Đã thêm khu nuôi "${payload.name}"`)
    },

    async addPond(payload) {
      const res = await farmApi.storePond(payload)
      this.applyState(res.state)
      this.notify(`Đã tạo chuồng "${payload.name}"`)
    },

    async startSeason(pondId, payload) {
      const res = await farmApi.startSeason({ pondId, ...payload })
      this.applyState(res.state)
      this.notify('Đã nhập đàn và khởi tạo lứa nuôi mới')
    },

    async recordMeal(payload) {
      const res = await farmApi.storeMeal(payload)
      this.applyState(res.state)
      this.notify('Đã lưu phiếu ghi cám và trừ tồn kho')
    },

    async addTodo(payload) {
      const res = await farmApi.storeTodo(payload)
      this.applyState(res.state)
      this.notify('Đã thêm công việc chăn nuôi')
    },

    async toggleTodo(id) {
      const res = await farmApi.toggleTodo(id)
      this.applyState(res.state)
    },

    async recordHealth(payload) {
      const res = await farmApi.storeHealth(payload)
      this.applyState(res.state)
      this.notify('Đã cập nhật cân nặng & hao hụt đàn')
    },

    async recordEnvironment(payload) {
      const res = await farmApi.storeEnvironment(payload)
      this.applyState(res.state)
      this.notify('Đã ghi nhận chỉ số môi trường')
    },

    async addProduct(payload) {
      const res = await farmApi.storeProduct(payload)
      this.applyState(res.state)
      this.notify(`Đã thêm hàng hóa "${payload.name}"`)
    },

    async stockTransaction(payload) {
      const res = await farmApi.inventoryTx(payload)
      this.applyState(res.state)
      this.notify(payload.type === 'in' ? 'Đã nhập kho thành công' : 'Đã xuất kho thành công')
    },

    async createOrder(payload) {
      const res = await farmApi.storeOrder(payload)
      this.applyState(res.state)
      this.notify(`Đã tạo đơn bán hàng ${res.order_id}`)
    },

    async addCashflow(payload) {
      const res = await farmApi.storeCashflow(payload)
      this.applyState(res.state)
      this.notify(payload.type === 'income' ? 'Đã tạo phiếu thu' : 'Đã tạo phiếu chi')
    },

    async toggleAddon(id) {
      const res = await farmApi.toggleAddon(id)
      this.applyState(res.state)
      this.notify('Đã cập nhật trạng thái ứng dụng')
    },

    async updateFarm(payload) {
      const res = await farmApi.updateFarm(payload)
      this.applyState(res.state)
      this.notify('Đã lưu thông tin cơ sở')
    },

    async askAi(message) {
      const res = await farmApi.aiChat(message)
      return res.reply
    },

    async resetDemoData() {
      const res = await farmApi.resetDemo()
      this.applyState(res.state)
      this.notify('Đã khôi phục dữ liệu mẫu SQLite')
    }
  }
})
