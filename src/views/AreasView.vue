<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatShortMoney, formatNumber, todayISO } from '@/utils/format'
import { PlusCircle, Layers, Play, Eye, X } from 'lucide-vue-next'

const router = useRouter()
const store = useFarmStore()

// Inline table column filters (exact FarmGo 1255 pattern)
const filterName = ref('')
const filterArea = ref('all')
const filterStatus = ref('all')
const displayItems = ref(15)

const showAreaListModal = ref(false)
const showPondModal = ref(false)
const startSeasonPond = ref(null)
const detailPond = ref(null)

const areaForm = ref({ name: '', code: '', location: '', manager: '' })
const pondForm = ref({ areaId: '', name: '', code: '', capacity: 2500 })
const seasonForm = ref({
  breed: 'Gà Ross 308',
  initialQty: 2000,
  targetDays: 45,
  targetWeightKg: 2.6,
  seedCost: 28000000,
  startDate: todayISO()
})

const filteredPonds = computed(() =>
  store.ponds.filter((p) => {
    if (filterName.value.trim()) {
      const q = filterName.value.toLowerCase()
      if (!p.name.toLowerCase().includes(q) && !p.code.toLowerCase().includes(q)) return false
    }
    if (filterArea.value !== 'all' && p.areaId !== filterArea.value) return false
    if (filterStatus.value !== 'all' && p.status !== filterStatus.value) return false
    return true
  })
)

function getAreaName(areaId) {
  return store.areas.find((a) => a.id === areaId)?.name || '—'
}

function getMetric(pondId) {
  return store.pondMetrics.find((m) => m.pond.id === pondId)
}

function statusBadge(status) {
  if (status === 'active') return { label: 'Đang hoạt động', cls: 'badge-soft-success' }
  if (status === 'cleaning') return { label: 'Đang sát trùng', cls: 'badge-soft-warning' }
  return { label: 'Chuồng trống', cls: 'badge-soft-secondary' }
}

function openAddPond() {
  pondForm.value = { areaId: store.areas[0]?.id || '', name: '', code: '', capacity: 2500 }
  showPondModal.value = true
}

async function submitArea() {
  if (!areaForm.value.name.trim()) return
  await store.addArea(areaForm.value)
  areaForm.value = { name: '', code: '', location: '', manager: '' }
}

async function submitPond() {
  if (!pondForm.value.name.trim()) return
  await store.addPond(pondForm.value)
  showPondModal.value = false
}

function openStartSeason(pond) {
  startSeasonPond.value = pond
  seasonForm.value = {
    breed: 'Gà Ross 308',
    initialQty: Math.min(2000, pond.capacity),
    targetDays: 45,
    targetWeightKg: 2.6,
    seedCost: Math.min(2000, pond.capacity) * 14000,
    startDate: todayISO()
  }
}

async function submitStartSeason() {
  if (!startSeasonPond.value) return
  await store.startSeason(startSeasonPond.value.id, seasonForm.value)
  startSeasonPond.value = null
}
</script>

<template>
  <!-- Single Clean Card (exact FarmGo 1255 layout: toolbar + inline-filter table) -->
  <div class="card">
    <div class="card-body">
      <div class="card-toolbar">
        <div class="d-flex align-items-center" style="gap: 8px; font-size: 12.5px; color: #596b8c">
          <span>Hiển thị</span>
          <select v-model="displayItems" class="form-control form-control-sm" style="width: 68px">
            <option :value="15">15</option>
            <option :value="30">30</option>
            <option :value="50">50</option>
          </select>
          <span>/ {{ filteredPonds.length }} chuồng nuôi</span>
        </div>

        <div class="d-flex align-items-center" style="gap: 8px">
          <button class="btn btn-outline-primary btn-sm" @click="showAreaListModal = true">
            <Layers :size="13" class="mr-1" /> Danh sách khu nuôi
          </button>
          <button class="btn btn-primary btn-sm" @click="openAddPond">
            <PlusCircle :size="13" class="mr-1" /> Tạo Chuồng
          </button>
        </div>
      </div>

      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="label-x">
            <tr>
              <th style="min-width: 150px">
                <span class="th-label">Chuồng</span>
                <input
                  v-model="filterName"
                  class="form-control th-filter"
                  placeholder="Tìm tên chuồng..."
                />
              </th>
              <th style="min-width: 180px">
                <span class="th-label">Khu nuôi</span>
                <select v-model="filterArea" class="form-control th-filter">
                  <option value="all">Tất cả</option>
                  <option v-for="a in store.areas" :key="a.id" :value="a.id">{{ a.name }}</option>
                </select>
              </th>
              <th style="min-width: 145px">
                <span class="th-label">Trạng thái hoạt động</span>
                <select v-model="filterStatus" class="form-control th-filter">
                  <option value="all">Tất cả</option>
                  <option value="active">Đang hoạt động</option>
                  <option value="empty">Chuồng trống</option>
                  <option value="cleaning">Đang sát trùng</option>
                </select>
              </th>
              <th>
                <span class="th-label">Lứa / Vật nuôi</span>
              </th>
              <th class="text-right">
                <span class="th-label">Ngày tuổi</span>
              </th>
              <th class="text-right">
                <span class="th-label">Hiện tại / Sống</span>
              </th>
              <th class="text-right">
                <span class="th-label">TB (kg) · FCR</span>
              </th>
              <th class="text-right">
                <span class="th-label">Chi phí tích lũy</span>
              </th>
              <th class="text-right" style="width: 130px">
                <span class="th-label">Thao tác</span>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="pond in filteredPonds.slice(0, displayItems)" :key="pond.id">
              <td>
                <a
                  href="javascript:void(0)"
                  class="font-weight-bold"
                  @click.prevent="pond.season ? (detailPond = pond) : openStartSeason(pond)"
                >
                  {{ pond.name }}
                </a>
                <div class="text-muted" style="font-size: 11px">{{ pond.code }} · Sức chứa {{ formatNumber(pond.capacity) }}</div>
              </td>
              <td>{{ getAreaName(pond.areaId) }}</td>
              <td>
                <span class="badge" :class="statusBadge(pond.status).cls">
                  {{ statusBadge(pond.status).label }}
                </span>
              </td>
              <td>
                <template v-if="pond.season">
                  <strong>{{ pond.season.breed }}</strong>
                  <div class="text-muted" style="font-size: 11px">{{ pond.season.code }} · Từ {{ pond.season.startDate }}</div>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="text-right font-mono">
                {{ pond.season ? `${pond.season.ageDays}/${pond.season.targetDays}` : '—' }}
              </td>
              <td class="text-right font-mono">
                <template v-if="pond.season && getMetric(pond.id)">
                  <strong>{{ formatNumber(pond.season.currentQty) }}</strong>
                  <div class="text-muted" style="font-size: 11px">{{ getMetric(pond.id).survivalRate }}%</div>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="text-right font-mono">
                <template v-if="pond.season && getMetric(pond.id)">
                  <span>{{ pond.season.avgWeightKg }} kg</span>
                  <div>
                    <span
                      class="badge"
                      :class="getMetric(pond.id).fcr <= 1.7 ? 'badge-soft-success' : getMetric(pond.id).fcr <= 2.0 ? 'badge-soft-warning' : 'badge-soft-danger'"
                    >
                      FCR {{ getMetric(pond.id).fcr }}
                    </span>
                  </div>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="text-right font-mono">
                <template v-if="getMetric(pond.id)">
                  <strong>{{ formatShortMoney(getMetric(pond.id).totalCost) }}</strong>
                  <div
                    style="font-size: 11px"
                    :class="getMetric(pond.id).estProfit >= 0 ? 'text-success' : 'text-danger'"
                  >
                    Lãi DK {{ formatShortMoney(getMetric(pond.id).estProfit) }}
                  </div>
                </template>
                <span v-else class="text-muted">—</span>
              </td>
              <td class="text-right text-nowrap">
                <button v-if="pond.season" class="btn btn-default btn-sm" @click="detailPond = pond">
                  <Eye :size="12" /> Chi tiết
                </button>
                <button v-else class="btn btn-primary btn-sm" @click="openStartSeason(pond)">
                  <Play :size="12" /> Bắt đầu vụ mới
                </button>
              </td>
            </tr>
            <tr v-if="!filteredPonds.length">
              <td colspan="9" class="text-center text-muted py-4">Không tìm thấy chuồng nuôi phù hợp.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Danh sách Khu nuôi & Thêm mới -->
    <div v-if="showAreaListModal" class="vue-modal-backdrop" @click.self="showAreaListModal = false">
      <div class="vue-modal-dialog modal-lg">
        <div class="vue-modal-header">
          <h5>Danh sách khu nuôi</h5>
          <button class="header-icon-btn" @click="showAreaListModal = false"><X :size="15" /></button>
        </div>
        <div class="vue-modal-body">
          <table class="table table-sm table-bordered mb-3">
            <thead class="thead-light">
              <tr>
                <th>Mã</th>
                <th>Tên khu nuôi</th>
                <th>Vị trí</th>
                <th>Phụ trách</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="a in store.areas" :key="a.id">
                <td class="font-mono">{{ a.code }}</td>
                <td><strong>{{ a.name }}</strong></td>
                <td class="text-muted">{{ a.location }}</td>
                <td>{{ a.manager }}</td>
              </tr>
            </tbody>
          </table>

          <form class="border-top pt-3" @submit.prevent="submitArea">
            <strong class="d-block mb-2">Thêm khu nuôi mới</strong>
            <div class="form-row">
              <div class="form-group col-md-5">
                <input v-model="areaForm.name" class="form-control form-control-sm" required placeholder="Tên khu nuôi *" />
              </div>
              <div class="form-group col-md-2">
                <input v-model="areaForm.code" class="form-control form-control-sm" placeholder="Mã (KD)" />
              </div>
              <div class="form-group col-md-3">
                <input v-model="areaForm.manager" class="form-control form-control-sm" placeholder="Phụ trách" />
              </div>
              <div class="form-group col-md-2">
                <button type="submit" class="btn btn-primary btn-sm btn-block">+ Thêm</button>
              </div>
            </div>
          </form>
        </div>
        <div class="vue-modal-footer">
          <button class="btn btn-default btn-sm" @click="showAreaListModal = false">Đóng lại</button>
        </div>
      </div>
    </div>

    <!-- Modal: Tạo Chuồng -->
    <div v-if="showPondModal" class="vue-modal-backdrop" @click.self="showPondModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Tạo Chuồng nuôi</h5>
          <button class="header-icon-btn" @click="showPondModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitPond">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Khu nuôi *</label>
              <select v-model="pondForm.areaId" class="form-control" required>
                <option v-for="a in store.areas" :key="a.id" :value="a.id">{{ a.name }}</option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group col-md-7">
                <label>Tên chuồng *</label>
                <input v-model="pondForm.name" class="form-control" required placeholder="VD: Chuồng A3" />
              </div>
              <div class="form-group col-md-5">
                <label>Mã chuồng</label>
                <input v-model="pondForm.code" class="form-control" placeholder="VD: CH-A3" />
              </div>
            </div>
            <div class="form-group mb-0">
              <label>Sức chứa (con)</label>
              <input v-model.number="pondForm.capacity" type="number" min="100" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showPondModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Bắt đầu vụ mới -->
    <div v-if="startSeasonPond" class="vue-modal-backdrop" @click.self="startSeasonPond = null">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Bắt đầu vụ mới — {{ startSeasonPond.name }}</h5>
          <button class="header-icon-btn" @click="startSeasonPond = null"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitStartSeason">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Giống vật nuôi *</label>
              <input v-model="seasonForm.breed" class="form-control" required />
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Ngày nhập đàn</label>
                <input v-model="seasonForm.startDate" type="date" class="form-control" />
              </div>
              <div class="form-group col-md-6">
                <label>Số lượng giống (con)</label>
                <input v-model.number="seasonForm.initialQty" type="number" min="50" class="form-control" required />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Số ngày nuôi mục tiêu</label>
                <input v-model.number="seasonForm.targetDays" type="number" min="15" class="form-control" />
              </div>
              <div class="form-group col-md-6">
                <label>Trọng lượng mục tiêu (kg)</label>
                <input v-model.number="seasonForm.targetWeightKg" type="number" step="0.1" class="form-control" />
              </div>
            </div>
            <div class="form-group mb-0">
              <label>Chi phí con giống (VNĐ)</label>
              <input v-model.number="seasonForm.seedCost" type="number" step="100000" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="startSeasonPond = null">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Bắt đầu hoạt động</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Chi tiết lứa nuôi -->
    <div v-if="detailPond && getMetric(detailPond.id)" class="vue-modal-backdrop" @click.self="detailPond = null">
      <div class="vue-modal-dialog modal-lg">
        <div class="vue-modal-header">
          <h5>Chi tiết lứa {{ detailPond.season.code }} — {{ detailPond.name }}</h5>
          <button class="header-icon-btn" @click="detailPond = null"><X :size="15" /></button>
        </div>
        <div class="vue-modal-body">
          <div class="row mb-3">
            <div class="col-6 col-md-3 mb-2">
              <div class="border rounded p-2 bg-light">
                <small class="text-muted">Tỷ lệ sống</small>
                <div class="font-weight-bold font-mono" style="font-size: 16px">{{ getMetric(detailPond.id).survivalRate }}%</div>
                <small class="text-muted">Hao hụt {{ detailPond.season.deadQty }} con</small>
              </div>
            </div>
            <div class="col-6 col-md-3 mb-2">
              <div class="border rounded p-2 bg-light">
                <small class="text-muted">FCR hiện tại</small>
                <div class="font-weight-bold font-mono" style="font-size: 16px">{{ getMetric(detailPond.id).fcr }}</div>
                <small class="text-muted">{{ formatNumber(detailPond.season.feedConsumedKg) }} kg cám</small>
              </div>
            </div>
            <div class="col-6 col-md-3 mb-2">
              <div class="border rounded p-2 bg-light">
                <small class="text-muted">Giá thành / kg</small>
                <div class="font-weight-bold font-mono" style="font-size: 16px">{{ formatMoney(getMetric(detailPond.id).costPerKg) }}</div>
                <small class="text-muted">Sinh khối {{ formatNumber(getMetric(detailPond.id).totalBiomassKg) }} kg</small>
              </div>
            </div>
            <div class="col-6 col-md-3 mb-2">
              <div class="border rounded p-2 bg-light">
                <small class="text-muted">Lãi dự kiến</small>
                <div class="font-weight-bold font-mono" style="font-size: 16px" :class="getMetric(detailPond.id).estProfit >= 0 ? 'text-success' : 'text-danger'">
                  {{ formatShortMoney(getMetric(detailPond.id).estProfit) }}
                </div>
                <small class="text-muted">DT DK {{ formatShortMoney(getMetric(detailPond.id).estRevenue) }}</small>
              </div>
            </div>
          </div>

          <table class="table table-bordered table-sm">
            <thead class="thead-light">
              <tr>
                <th>Hạng mục chi phí</th>
                <th class="text-right">Số tiền</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Con giống ({{ formatNumber(detailPond.season.initialQty) }} con)</td>
                <td class="text-right font-mono">{{ formatMoney(detailPond.season.seedCost) }}</td>
              </tr>
              <tr>
                <td>Thức ăn / Cám ({{ formatNumber(detailPond.season.feedConsumedKg) }} kg)</td>
                <td class="text-right font-mono">{{ formatMoney(detailPond.season.feedCost) }}</td>
              </tr>
              <tr>
                <td>Thuốc thú y & Vắc-xin</td>
                <td class="text-right font-mono">{{ formatMoney(detailPond.season.medicineCost) }}</td>
              </tr>
              <tr>
                <td>Điện, nước, nhân công & chi phí khác</td>
                <td class="text-right font-mono">{{ formatMoney(detailPond.season.otherCost) }}</td>
              </tr>
              <tr style="background: var(--brand-soft)">
                <td><strong>Tổng chi phí tích lũy</strong></td>
                <td class="text-right font-mono"><strong>{{ formatMoney(getMetric(detailPond.id).totalCost) }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="vue-modal-footer">
          <button class="btn btn-default btn-sm" @click="detailPond = null">Đóng lại</button>
          <button class="btn btn-primary btn-sm" @click="detailPond = null; router.push('/orders')">
            Tạo đơn thu hoạch
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
