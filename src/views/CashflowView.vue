<script setup>
import { ref, computed } from 'vue'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, todayISO } from '@/utils/format'
import { ChevronDown, ArrowDownLeft, ArrowUpRight, X } from 'lucide-vue-next'

const store = useFarmStore()
const filterType = ref('all')
const filterTarget = ref('')
const showAddDrop = ref(false)
const showModal = ref(false)

const form = ref({
  date: todayISO(),
  type: 'expense',
  category: 'Tiền điện',
  fund: 'Quỹ tiền mặt',
  target: '',
  seasonCode: '',
  amount: 2500000,
  note: ''
})

const expenseCategories = [
  'Tiền điện',
  'Tiền nước',
  'Công nhân',
  'Nhập cám chăn nuôi',
  'Thuốc & Vắc-xin',
  'Khấu hao tài sản',
  'Vật tư dùng chung',
  'Chi phí khác'
]

const incomeCategories = [
  'Thu tiền bán / thu hoạch',
  'Thu công nợ khách hàng',
  'Thu bán phân / phụ phẩm',
  'Thu nhập khác'
]

const filteredCashflows = computed(() =>
  store.cashflows.filter((c) => {
    if (filterType.value !== 'all' && c.type !== filterType.value) return false
    if (filterTarget.value.trim()) {
      const q = filterTarget.value.toLowerCase()
      return c.target.toLowerCase().includes(q) || c.category.toLowerCase().includes(q) || c.id.toLowerCase().includes(q)
    }
    return true
  })
)

const filteredNetTotal = computed(() =>
  filteredCashflows.value.reduce((s, c) => s + (c.type === 'income' ? c.amount : -c.amount), 0)
)

function openModal(type) {
  showAddDrop.value = false
  form.value = {
    date: todayISO(),
    type,
    category: type === 'income' ? incomeCategories[0] : expenseCategories[0],
    fund: 'Quỹ tiền mặt',
    target: '',
    seasonCode: store.activePonds[0]?.season?.code || '',
    amount: 0,
    note: ''
  }
  showModal.value = true
}

async function submit() {
  await store.addCashflow(form.value)
  showModal.value = false
}
</script>

<template>
  <!-- Single Clean Card (exact FarmGo 9411 layout: summary left + Lập phiếu dropdown right + inline-filter table) -->
  <div class="card">
    <div class="card-body">
      <div class="card-toolbar">
        <div style="font-size: 13px; color: #596b8c">
          Có <strong>{{ filteredCashflows.length }}</strong> bản ghi, tổng tiền:
          <strong class="font-mono" style="color: #000">{{ formatMoney(filteredNetTotal) }}</strong>
        </div>

        <div class="vue-dropdown">
          <button class="btn btn-primary btn-sm" @click="showAddDrop = !showAddDrop">
            Lập phiếu <ChevronDown :size="13" class="ml-1" />
          </button>
          <div v-if="showAddDrop" class="vue-dropdown-menu">
            <button class="vue-dropdown-item" @click="openModal('expense')">
              <ArrowUpRight :size="14" class="text-danger" /> Lập phiếu chi
            </button>
            <button class="vue-dropdown-item" @click="openModal('income')">
              <ArrowDownLeft :size="14" class="text-success" /> Lập phiếu thu
            </button>
          </div>
        </div>
      </div>

      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="label-x">
            <tr>
              <th><span class="th-label">Mã phiếu</span></th>
              <th><span class="th-label">Ngày chứng từ</span></th>
              <th style="min-width: 155px">
                <span class="th-label">Loại giao dịch</span>
                <select v-model="filterType" class="form-control th-filter">
                  <option value="all">Tất cả</option>
                  <option value="income">Phiếu thu</option>
                  <option value="expense">Phiếu chi</option>
                </select>
              </th>
              <th style="min-width: 190px">
                <span class="th-label">Liên hệ / Nội dung</span>
                <input v-model="filterTarget" class="form-control th-filter" placeholder="Tìm đối tượng..." />
              </th>
              <th><span class="th-label">Quỹ tiền</span></th>
              <th><span class="th-label">Đối tượng hạch toán</span></th>
              <th class="text-right"><span class="th-label">Số tiền</span></th>
              <th><span class="th-label">Ghi chú</span></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in filteredCashflows" :key="c.id">
              <td class="font-mono font-weight-bold">{{ c.id }}</td>
              <td class="font-mono">{{ c.date }}</td>
              <td>
                <span class="badge" :class="c.type === 'income' ? 'badge-soft-success' : 'badge-soft-danger'">
                  {{ c.category }}
                </span>
              </td>
              <td><strong>{{ c.target }}</strong></td>
              <td>{{ c.fund }}</td>
              <td>
                <span v-if="c.seasonCode" class="badge badge-soft-primary">{{ c.seasonCode }}</span>
                <span v-else class="text-muted">Không hạch toán</span>
              </td>
              <td class="text-right font-mono font-weight-bold" :class="c.type === 'income' ? 'text-success' : 'text-danger'">
                {{ c.type === 'income' ? '+' : '-' }}{{ formatMoney(c.amount) }}
              </td>
              <td class="text-muted">{{ c.note }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="showModal" class="vue-modal-backdrop" @click.self="showModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>{{ form.type === 'income' ? 'Lập phiếu thu' : 'Lập phiếu chi' }}</h5>
          <button class="header-icon-btn" @click="showModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submit">
          <div class="vue-modal-body">
            <div class="form-row">
              <div class="form-group col-md-5">
                <label>Ngày chứng từ</label>
                <input v-model="form.date" type="date" class="form-control" required />
              </div>
              <div class="form-group col-md-7">
                <label>Loại phiếu</label>
                <select v-model="form.category" class="form-control">
                  <option v-for="cat in form.type === 'income' ? incomeCategories : expenseCategories" :key="cat" :value="cat">
                    {{ cat }}
                  </option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Loại quỹ tiền</label>
                <select v-model="form.fund" class="form-control">
                  <option>Quỹ tiền mặt</option>
                  <option>Tài khoản ngân hàng</option>
                  <option>Quỹ tổng hợp</option>
                </select>
              </div>
              <div class="form-group col-md-6">
                <label>Đối tượng hạch toán (Lứa nuôi)</label>
                <select v-model="form.seasonCode" class="form-control">
                  <option value="">Không hạch toán</option>
                  <option v-for="p in store.activePonds" :key="p.id" :value="p.season.code">
                    {{ p.season.code }} — {{ p.name }}
                  </option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-7">
                <label>Người giao dịch *</label>
                <input v-model="form.target" class="form-control" required />
              </div>
              <div class="form-group col-md-5">
                <label>Số tiền (VNĐ) *</label>
                <input v-model.number="form.amount" type="number" min="1000" step="10000" class="form-control" required />
              </div>
            </div>
            <div class="form-group mb-0">
              <label>Ghi chú</label>
              <input v-model="form.note" class="form-control" />
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
