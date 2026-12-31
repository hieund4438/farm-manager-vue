import axios from 'axios'

export const DOMAIN = 'nguyenduchieu'

export const api = axios.create({
  baseURL: `/${DOMAIN}/data`,
  headers: {
    'X-Requested-With': 'XMLHttpRequest',
    'Content-Type': 'application/json'
  },
  timeout: 15000
})

export const farmApi = {
  bootstrap: () => api.get('/bootstrap').then((r) => r.data),
  storeArea: (payload) => api.post('/area/store', payload).then((r) => r.data),
  storePond: (payload) => api.post('/pond/store', payload).then((r) => r.data),
  startSeason: (payload) => api.post('/season/start', payload).then((r) => r.data),
  storeMeal: (payload) => api.post('/meals/store', payload).then((r) => r.data),
  storeTodo: (payload) => api.post('/todo/store', payload).then((r) => r.data),
  toggleTodo: (id) => api.post('/todo/toggle', { id }).then((r) => r.data),
  storeHealth: (payload) => api.post('/health/store', payload).then((r) => r.data),
  storeEnvironment: (payload) => api.post('/environment/store', payload).then((r) => r.data),
  storeProduct: (payload) => api.post('/product/store', payload).then((r) => r.data),
  inventoryTx: (payload) => api.post('/inventory/transaction', payload).then((r) => r.data),
  storeOrder: (payload) => api.post('/order/store', payload).then((r) => r.data),
  storeCashflow: (payload) => api.post('/cashflow/store', payload).then((r) => r.data),
  toggleAddon: (id) => api.post('/app/toggle', { id }).then((r) => r.data),
  updateFarm: (payload) => api.post('/farm/update', payload).then((r) => r.data),
  changeTheme: (theme) => api.post('/farm/change-theme', { theme }).then((r) => r.data),
  dismissOnboarding: () => api.post('/step/dismiss').then((r) => r.data),
  readAllNotifications: () => api.post('/notifications/read-all').then((r) => r.data),
  aiChat: (message) => api.post('/ai/chat', { message }).then((r) => r.data),
  resetDemo: () => api.post('/demo/reset').then((r) => r.data)
}
