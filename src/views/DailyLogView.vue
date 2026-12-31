<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatNumber, todayISO } from '@/utils/format'
import {
  Wheat,
  Stethoscope,
  Thermometer,
  ClipboardList,
  ChevronLeft,
  ChevronRight,
  Plus,
  CheckCircle2,
  Circle,
  X
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const store = useFarmStore()

const activeTab = ref(route.params.tab || 'meal')
watch(
  () => route.params.tab,
  (val) => {
    activeTab.value = val || 'meal'
  }
)

function setTab(tab) {
  activeTab.value = tab
  router.replace('/daily/' + tab)
}

const shortcuts = [
  { id: 'meal', title: 'Ghi cám', desc: 'Quản lý thức ăn', color: '#795548', icon: Wheat },
  { id: 'health', title: 'Vật nuôi', desc: 'Chỉ số sức khỏe', color: '#57709e', icon: Stethoscope },
  { id: 'environment', title: 'Môi trường', desc: 'Chỉ số môi trường nuôi', color: '#00bcd4', icon: Thermometer },
  { id: 'todo', title: 'Ghi công việc', desc: 'Thuốc & chất xử lý', color: '#8bc34a', icon: ClipboardList }
]

const dateBarClass = computed(() => `navbar--${activeTab.value}`)

const selectedDate = ref(todayISO())
const areaKeyword = ref('')

function shiftDate(delta) {
  const d = new Date(selectedDate.value)
  d.setDate(d.getDate() + delta)
  selectedDate.value = d.toISOString().slice(0, 10)
}

// Meal sessions per area (default 2: Cữ 1 Sáng, Cữ 2 Chiều; user can click "+ Thêm 1 cữ")
const areaMealCounts = ref({})
function mealCountFor(areaId) {
  return areaMealCounts.value[areaId] || 2
}
function addMealColumn(areaId) {
  areaMealCounts.value[areaId] = Math.min(4, mealCountFor(areaId) + 1)
}

const visibleAreas = computed(() => {
  const kw = areaKeyword.value.trim().toLowerCase()
  return store.areas
    .map((a) => ({
      ...a,
      ponds: store.activePonds.filter((p) => p.areaId === a.id)
    }))
    .filter((a) => a.ponds.length > 0 && (!kw || a.name.toLowerCase().includes(kw) || a.ponds.some((p) => p.name.toLowerCase().includes(kw))))
})

const feedProducts = computed(() => store.products.filter((p) => p.categoryCode === 'DM000000'))

function getPondMealsForDate(pondId) {
  return store.mealLogs.filter((m) => m.pondId === pondId && m.date === selectedDate.value)
}

function getSlotValue(pondId, slotIdx) {
  const logs = getPondMealsForDate(pondId)
  if (!logs.length) return null
  const first = logs[0]
  if (slotIdx === 1 && first.morningKg > 0) return { productName: first.productName, kg: first.morningKg }
  if (slotIdx === 2 && first.afternoonKg > 0) return { productName: first.productName, kg: first.afternoonKg }
  const extra = logs[slotIdx - 1]
  if (slotIdx > 2 && extra) return { productName: extra.productName, kg: extra.totalKg }
  return null
}

function getPondTotalForDate(pondId) {
  return getPondMealsForDate(pondId).reduce((s, m) => s + m.totalKg, 0)
}

// Quick Meal Modal (exact FarmGo "Cho ăn" popup)
const mealModal = ref(null) // { pond, slot }
const mealForm = ref({ productId: '', kg: 150, note: '' })

function openMealModal(pond, slot) {
  mealModal.value = { pond, slot }
  mealForm.value = {
    productId: feedProducts.value[0]?.id || '',
    kg: 150,
    note: ''
  }
}

async function submitMealSlot() {
  if (!mealModal.value) return
  const { pond, slot } = mealModal.value
  await store.recordMeal({
    date: selectedDate.value,
    pondId: pond.id,
    productId: mealForm.value.productId,
    morningKg: slot === 1 ? mealForm.value.kg : 0,
    afternoonKg: slot !== 1 ? mealForm.value.kg : 0,
    note: mealForm.value.note || `Cữ ${slot}`
  })
  mealModal.value = null
}

// Modals for Health, Environment, Todo
const showHealthModal = ref(false)
const showEnvModal = ref(false)
const showTodoModal = ref(false)

const healthForm = ref({ pondId: '', avgWeightKg: 2.35, lossQty: 0, dungStatus: 'Bình thường', note: '' })
const envForm = ref({ pondId: '', tempAir: 26.5, humidity: 66, phWater: 7.1, nh3: 12, note: '' })
const todoForm = ref({ pondId: '', taskType: 'medicine', method: 'drink', title: '', assignee: 'Nguyễn Văn Hùng' })

function openHealthModal() {
  healthForm.value.pondId = store.activePonds[0]?.id || ''
  showHealthModal.value = true
}
function openEnvModal() {
  envForm.value.pondId = store.activePonds[0]?.id || ''
  showEnvModal.value = true
}
function openTodoModal() {
  todoForm.value.pondId = store.activePonds[0]?.id || ''
  showTodoModal.value = true
}

async function submitHealth() {
  await store.recordHealth({ date: selectedDate.value, ...healthForm.value })
  showHealthModal.value = false
}
async function submitEnv() {
  await store.recordEnvironment({ date: selectedDate.value, ...envForm.value })
  showEnvModal.value = false
}
async function submitTodo() {
  if (!todoForm.value.title.trim()) return
  await store.addTodo({ date: selectedDate.value, ...todoForm.value })
  todoForm.value.title = ''
  showTodoModal.value = false
}

function pondName(id) {
  return store.ponds.find((p) => p.id === id)?.name || id
}

const methodLabels = { drink: 'Uống', inject: 'Tiêm', spray: 'Phun', drops: 'Nhỏ' }
const taskTypeLabels = { default: 'Mặc định', medicine: 'Vắc-xin & Thuốc', environment: 'Xử lý môi trường' }
</script>

<template>
  <div>
    <!-- 1. DairyShortcut (4 compact 46px cards matching FarmGo 9314) -->
    <div class="shortcuts-row shortcuts-sm">
      <div
        v-for="sc in shortcuts"
        :key="sc.id"
        class="card card-shortcut"
        :class="['card-shortcut--' + sc.id, { active: activeTab === sc.id }]"
        @click="setTab(sc.id)"
      >
        <a href="javascript:void(0)" @click.prevent>
          <span class="shortcut-circle" :style="{ backgroundColor: sc.color }">
            <component :is="sc.icon" :size="14" />
          </span>
          <div class="shortcut-text">
            {{ sc.title }}
            <span>{{ sc.desc }}</span>
          </div>
        </a>
      </div>
    </div>

    <!-- 2. DateBar (colored strip per module: search left + date switcher right) -->
    <div class="date-bar" :class="dateBarClass">
      <div class="d-flex align-items-center" style="gap: 8px">
        <input
          v-model="areaKeyword"
          class="form-control form-control-sm"
          style="width: 220px; border: none"
          placeholder="Tìm khu nuôi, chuồng..."
        />
      </div>

      <div class="date-nav-group">
        <button class="date-nav-btn" title="Ngày trước" @click="shiftDate(-1)">
          <ChevronLeft :size="15" />
        </button>
        <input
          v-model="selectedDate"
          type="date"
          class="form-control form-control-sm"
          style="width: 140px; border: none; font-weight: 600"
        />
        <button class="date-nav-btn" title="Ngày sau" @click="shiftDate(1)">
          <ChevronRight :size="15" />
        </button>
      </div>
    </div>

    <!-- TAB 1: GHI CÁM (Exact Area Card x Pond x Cữ ăn Matrix from chunk 9314) -->
    <div v-if="activeTab === 'meal'">
      <div v-for="area in visibleAreas" :key="area.id" class="card mb-3">
        <div class="card-header py-2">
          <h5 class="card-title-bar">{{ area.name }}</h5>
          <button class="btn btn-outline-primary btn-sm" @click="addMealColumn(area.id)">
            <Plus :size="12" /> Thêm 1 cữ
          </button>
        </div>
        <div class="table-responsive">
          <table class="table table-bordered table-hover mb-0">
            <thead>
              <tr>
                <th style="width: 190px">Chuồng nuôi</th>
                <th v-for="slot in mealCountFor(area.id)" :key="slot" class="text-center">
                  Cữ {{ slot }}
                </th>
                <th class="text-center" style="width: 120px">Tổng cữ ăn</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="pond in area.ponds" :key="pond.id">
                <td>
                  <strong class="text-uppercase" style="color: #2b2b2b">{{ pond.name }}</strong>
                  <div class="text-muted" style="font-size: 11.5px">
                    Ngày {{ pond.season.ageDays }} · {{ pond.season.breed }}
                  </div>
                </td>
                <td v-for="slot in mealCountFor(area.id)" :key="slot">
                  <div v-if="getSlotValue(pond.id, slot)" class="meal-cell-box">
                    <div class="font-weight-bold text-truncate" style="color: #795548">
                      {{ getSlotValue(pond.id, slot).kg }} Kg
                    </div>
                    <div class="text-muted text-truncate" style="font-size: 11px">
                      {{ getSlotValue(pond.id, slot).productName }}
                    </div>
                  </div>
                  <div v-else class="meal-cell-empty" @click="openMealModal(pond, slot)">
                    + Cho ăn
                  </div>
                </td>
                <td class="text-center font-mono font-weight-bold" style="background: #fafbfc">
                  {{ formatNumber(getPondTotalForDate(pond.id)) }} Kg
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: THEO DÕI VẬT NUÔI -->
    <div v-else-if="activeTab === 'health'" class="card">
      <div class="card-body">
        <div class="card-toolbar">
          <strong style="font-size: 13.5px">Nhật ký sức khỏe & hao hụt vật nuôi</strong>
          <button class="btn btn-primary btn-sm" @click="openHealthModal">
            <Plus :size="13" /> Ghi nhận vật nuôi
          </button>
        </div>
        <div class="table-responsive">
          <table class="table table-hover table-striped">
            <thead>
              <tr>
                <th>Ngày</th>
                <th>Chuồng</th>
                <th class="text-right">Cân nặng TB</th>
                <th class="text-right">Hao hụt (con)</th>
                <th>Tình trạng phân</th>
                <th>Ghi chú</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="h in store.healthLogs" :key="h.id">
                <td class="font-mono">{{ h.date }}</td>
                <td><strong>{{ pondName(h.pondId) }}</strong></td>
                <td class="text-right font-mono font-weight-bold">{{ h.avgWeightKg }} kg</td>
                <td class="text-right font-mono" :class="h.lossQty > 0 ? 'text-danger font-weight-bold' : ''">
                  {{ h.lossQty > 0 ? '-' + h.lossQty : '0' }}
                </td>
                <td>
                  <span class="badge" :class="h.dungStatus === 'Bình thường' ? 'badge-soft-success' : 'badge-soft-warning'">
                    {{ h.dungStatus }}
                  </span>
                </td>
                <td class="text-muted">{{ h.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 3: MÔI TRƯỜNG -->
    <div v-else-if="activeTab === 'environment'" class="card">
      <div class="card-body">
        <div class="card-toolbar">
          <strong style="font-size: 13.5px">Chỉ số môi trường chuồng nuôi</strong>
          <button class="btn btn-primary btn-sm" @click="openEnvModal">
            <Plus :size="13" /> Ghi chỉ số môi trường
          </button>
        </div>
        <div class="table-responsive">
          <table class="table table-hover table-striped">
            <thead>
              <tr>
                <th>Ngày</th>
                <th>Chuồng</th>
                <th class="text-right">Nhiệt độ</th>
                <th class="text-right">Độ ẩm</th>
                <th class="text-right">pH nước</th>
                <th class="text-right">NH3 (ppm)</th>
                <th>Đánh giá</th>
                <th>Ghi chú</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="e in store.envLogs" :key="e.id">
                <td class="font-mono">{{ e.date }}</td>
                <td><strong>{{ pondName(e.pondId) }}</strong></td>
                <td class="text-right font-mono">{{ e.tempAir }}°C</td>
                <td class="text-right font-mono">{{ e.humidity }}%</td>
                <td class="text-right font-mono">{{ e.phWater }}</td>
                <td class="text-right font-mono">{{ e.nh3 }}</td>
                <td>
                  <span
                    class="badge"
                    :class="e.status === 'Tốt' ? 'badge-soft-success' : e.status === 'Cảnh báo' ? 'badge-soft-danger' : 'badge-soft-warning'"
                  >
                    {{ e.status }}
                  </span>
                </td>
                <td class="text-muted">{{ e.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 4: GHI CÔNG VIỆC -->
    <div v-else class="card">
      <div class="card-body">
        <div class="card-toolbar">
          <strong style="font-size: 13.5px">Công việc & Vắc-xin / Thuốc</strong>
          <button class="btn btn-primary btn-sm" @click="openTodoModal">
            <Plus :size="13" /> Tạo công việc
          </button>
        </div>
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr>
                <th style="width: 34px"></th>
                <th>Ngày</th>
                <th>Chuồng</th>
                <th>Nội dung công việc</th>
                <th>Loại / P.pháp</th>
                <th>Phụ trách</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="t in store.todoLogs" :key="t.id" style="cursor: pointer" @click="store.toggleTodo(t.id)">
                <td>
                  <CheckCircle2 v-if="t.done" :size="16" style="color: var(--brand)" />
                  <Circle v-else :size="16" class="text-muted" />
                </td>
                <td class="font-mono">{{ t.date }}</td>
                <td><strong>{{ pondName(t.pondId) }}</strong></td>
                <td :style="{ textDecoration: t.done ? 'line-through' : 'none', color: t.done ? '#8a9aa3' : '' }">
                  {{ t.title }}
                </td>
                <td>
                  <span class="badge badge-soft-info mr-1">{{ taskTypeLabels[t.taskType] }}</span>
                  <span class="badge badge-soft-secondary">{{ methodLabels[t.method] }}</span>
                </td>
                <td class="text-muted">{{ t.assignee }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Modal: Cho ăn (slot) -->
    <div v-if="mealModal" class="vue-modal-backdrop" @click.self="mealModal = null">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Cho ăn — {{ mealModal.pond.name }} (Cữ {{ mealModal.slot }} · {{ selectedDate }})</h5>
          <button class="header-icon-btn" @click="mealModal = null"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitMealSlot">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Danh sách cám trong kho *</label>
              <select v-model="mealForm.productId" class="form-control" required>
                <option v-for="prod in feedProducts" :key="prod.id" :value="prod.id">
                  {{ prod.name }} — Tồn {{ formatNumber(prod.stock) }} {{ prod.unit }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>Số lượng cám (Kg) *</label>
              <input v-model.number="mealForm.kg" type="number" min="1" step="0.5" class="form-control" required />
            </div>
            <div class="form-group mb-0">
              <label>Ghi chú</label>
              <input v-model="mealForm.note" class="form-control" placeholder="VD: Ăn khỏe, hết máng" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="mealModal = null">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Health -->
    <div v-if="showHealthModal" class="vue-modal-backdrop" @click.self="showHealthModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Ghi nhận theo dõi vật nuôi ({{ selectedDate }})</h5>
          <button class="header-icon-btn" @click="showHealthModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitHealth">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Chuồng *</label>
              <select v-model="healthForm.pondId" class="form-control" required>
                <option v-for="p in store.activePonds" :key="p.id" :value="p.id">{{ p.name }} ({{ formatNumber(p.season.currentQty) }} con)</option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group col-6">
                <label>Cân nặng TB (kg)</label>
                <input v-model.number="healthForm.avgWeightKg" type="number" step="0.01" class="form-control" />
              </div>
              <div class="form-group col-6">
                <label>Hao hụt (con)</label>
                <input v-model.number="healthForm.lossQty" type="number" min="0" class="form-control" />
              </div>
            </div>
            <div class="form-group">
              <label>Tình trạng phân</label>
              <select v-model="healthForm.dungStatus" class="form-control">
                <option>Bình thường</option>
                <option>Hơi lỏng nhẹ</option>
                <option>Phân trắng / xanh (Cần xử lý)</option>
              </select>
            </div>
            <div class="form-group mb-0">
              <label>Ghi chú</label>
              <input v-model="healthForm.note" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showHealthModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Environment -->
    <div v-if="showEnvModal" class="vue-modal-backdrop" @click.self="showEnvModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Ghi chỉ số môi trường ({{ selectedDate }})</h5>
          <button class="header-icon-btn" @click="showEnvModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitEnv">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Chuồng *</label>
              <select v-model="envForm.pondId" class="form-control" required>
                <option v-for="p in store.activePonds" :key="p.id" :value="p.id">{{ p.name }}</option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group col-6">
                <label>Nhiệt độ (°C)</label>
                <input v-model.number="envForm.tempAir" type="number" step="0.1" class="form-control" />
              </div>
              <div class="form-group col-6">
                <label>Độ ẩm (%)</label>
                <input v-model.number="envForm.humidity" type="number" class="form-control" />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-6">
                <label>pH nước</label>
                <input v-model.number="envForm.phWater" type="number" step="0.1" class="form-control" />
              </div>
              <div class="form-group col-6">
                <label>NH3 (ppm)</label>
                <input v-model.number="envForm.nh3" type="number" class="form-control" />
              </div>
            </div>
            <div class="form-group mb-0">
              <label>Ghi chú</label>
              <input v-model="envForm.note" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showEnvModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Todo -->
    <div v-if="showTodoModal" class="vue-modal-backdrop" @click.self="showTodoModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Tạo công việc mới ({{ selectedDate }})</h5>
          <button class="header-icon-btn" @click="showTodoModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitTodo">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Chuồng</label>
              <select v-model="todoForm.pondId" class="form-control">
                <option v-for="p in store.ponds" :key="p.id" :value="p.id">{{ p.name }}</option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group col-6">
                <label>Loại công việc</label>
                <select v-model="todoForm.taskType" class="form-control">
                  <option value="medicine">Vắc-xin & Thuốc</option>
                  <option value="environment">Xử lý môi trường</option>
                  <option value="default">Mặc định</option>
                </select>
              </div>
              <div class="form-group col-6">
                <label>P/pháp</label>
                <select v-model="todoForm.method" class="form-control">
                  <option value="drink">Uống</option>
                  <option value="inject">Tiêm</option>
                  <option value="spray">Phun</option>
                  <option value="drops">Nhỏ</option>
                </select>
              </div>
            </div>
            <div class="form-group">
              <label>Nội dung công việc *</label>
              <input v-model="todoForm.title" class="form-control" required />
            </div>
            <div class="form-group mb-0">
              <label>Nhân công phụ trách</label>
              <input v-model="todoForm.assignee" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showTodoModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
