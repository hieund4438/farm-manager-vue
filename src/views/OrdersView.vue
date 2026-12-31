<script setup>
import { ref, computed, watch } from 'vue'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatShortMoney, formatNumber, todayISO } from '@/utils/format'
import { Plus, X, QrCode } from 'lucide-vue-next'

const store = useFarmStore()
const showOrderModal = ref(false)
const qrOrder = ref(null)

const form = ref({
  date: todayISO(),
  customer: 'Thương lái Phạm Văn Long',
  pondId: '',
  qty: 300,
  totalKg: 690,
  unitPrice: 55000,
  paidAmount: 37950000,
  closeSeason: false
})

const selectedPond = computed(() => store.ponds.find((p) => p.id === form.value.pondId))

watch(
  () => [form.value.qty, form.value.pondId],
  () => {
    const pond = selectedPond.value
    if (pond?.season) {
      form.value.totalKg = +(form.value.qty * pond.season.avgWeightKg).toFixed(1)
    }
  }
)

const computedTotal = computed(() => Math.round((form.value.totalKg || 0) * (form.value.unitPrice || 0)))
watch(computedTotal, (val) => {
  form.value.paidAmount = val
})

function openModal() {
  if (store.activePonds.length) {
    const p = store.activePonds[0]
    form.value.pondId = p.id
    form.value.qty = Math.min(500, p.season.currentQty)
    form.value.totalKg = +(form.value.qty * p.season.avgWeightKg).toFixed(1)
    form.value.unitPrice = p.season.breed.includes('Ri') ? 78000 : p.season.breed.includes('Vịt') ? 49000 : 54000
    form.value.paidAmount = Math.round(form.value.totalKg * form.value.unitPrice)
  }
  showOrderModal.value = true
}

async function submitOrder() {
  await store.createOrder(form.value)
  showOrderModal.value = false
}

const totalSoldKg = computed(() => store.orders.reduce((s, o) => s + o.totalKg, 0))
const totalPaid = computed(() => store.orders.reduce((s, o) => s + o.paidAmount, 0))
</script>

<template>
  <div>
    <div class="d-flex justify-content-between align-items-center flex-wrap mb-3" style="gap: 10px">
      <div>
        <h5 class="mb-0 font-weight-bold">Quản lý bán hàng & Thu hoạch</h5>
        <small class="text-muted">Tổng doanh thu: <strong>{{ formatShortMoney(store.totalRevenue) }}</strong> · Công nợ: <strong class="text-danger">{{ formatShortMoney(store.totalRevenue - totalPaid) }}</strong></small>
      </div>
      <button class="btn btn-primary btn-sm" @click="openModal">
        <Plus :size="13" /> Tạo đơn thu hoạch / bán hàng
      </button>
    </div>

    <div class="row mb-1">
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Tổng số đơn bán</small>
          <strong class="font-mono" style="font-size: 18px">{{ store.orders.length }}</strong>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Sản lượng đã xuất</small>
          <strong class="font-mono" style="font-size: 18px">{{ formatNumber(totalSoldKg, 1) }} kg</strong>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Doanh thu bán hàng</small>
          <strong class="font-mono" style="font-size: 18px; color: var(--brand)">{{ formatShortMoney(store.totalRevenue) }}</strong>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Phải thu khách hàng</small>
          <strong class="font-mono text-danger" style="font-size: 18px">{{ formatShortMoney(store.totalRevenue - totalPaid) }}</strong>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h5 class="card-title-bar">Danh sách đơn bán & xuất chuồng</h5>
      </div>
      <div class="table-responsive">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th>Mã đơn</th>
              <th>Ngày</th>
              <th>Khách hàng</th>
              <th>Sản phẩm / Lứa</th>
              <th class="text-right">SL (con)</th>
              <th class="text-right">Tổng cân (kg)</th>
              <th class="text-right">Đơn giá</th>
              <th class="text-right">Thành tiền</th>
              <th>Thanh toán</th>
              <th class="text-right">QR</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="o in store.orders" :key="o.id">
              <td class="font-mono font-weight-bold">{{ o.id }}</td>
              <td class="font-mono">{{ o.date }}</td>
              <td><strong>{{ o.customer }}</strong></td>
              <td>
                <div>{{ o.productName }}</div>
                <small class="text-muted">Lứa: {{ o.seasonCode }}</small>
              </td>
              <td class="text-right font-mono">{{ formatNumber(o.qty) }}</td>
              <td class="text-right font-mono">{{ formatNumber(o.totalKg, 1) }}</td>
              <td class="text-right font-mono">{{ formatMoney(o.unitPrice) }}</td>
              <td class="text-right font-mono font-weight-bold">{{ formatMoney(o.totalAmount) }}</td>
              <td>
                <span
                  class="badge"
                  :class="o.paymentStatus === 'Thanh toán hoàn tất' ? 'badge-soft-success' : o.paymentStatus === 'Thanh toán còn thiếu' ? 'badge-soft-warning' : 'badge-soft-danger'"
                >
                  {{ o.paymentStatus }}
                </span>
              </td>
              <td class="text-right">
                <button class="btn btn-default btn-sm" @click="qrOrder = o">
                  <QrCode :size="13" />
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Create Order -->
    <div v-if="showOrderModal" class="vue-modal-backdrop" @click.self="showOrderModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Tạo đơn bán hàng / xuất chuồng</h5>
          <button class="header-icon-btn" @click="showOrderModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitOrder">
          <div class="vue-modal-body">
            <div class="form-row">
              <div class="form-group col-md-5">
                <label>Ngày xuất bán</label>
                <input v-model="form.date" type="date" class="form-control" required />
              </div>
              <div class="form-group col-md-7">
                <label>Khách hàng / Thương lái *</label>
                <input v-model="form.customer" class="form-control" required />
              </div>
            </div>
            <div class="form-group">
              <label>Chuồng xuất bán *</label>
              <select v-model="form.pondId" class="form-control" required>
                <option v-for="p in store.activePonds" :key="p.id" :value="p.id">
                  {{ p.name }} — {{ p.season.breed }} (còn {{ formatNumber(p.season.currentQty) }} con)
                </option>
              </select>
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Số con bán</label>
                <input v-model.number="form.qty" type="number" min="1" class="form-control" required />
              </div>
              <div class="form-group col-md-6">
                <label>Tổng cân (kg)</label>
                <input v-model.number="form.totalKg" type="number" step="0.1" class="form-control" required />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Đơn giá (VNĐ/kg)</label>
                <input v-model.number="form.unitPrice" type="number" step="500" class="form-control" required />
              </div>
              <div class="form-group col-md-6">
                <label>Thanh toán ngay (VNĐ)</label>
                <input v-model.number="form.paidAmount" type="number" min="0" class="form-control" />
              </div>
            </div>
            <div class="alert alert-success py-2 d-flex justify-content-between font-weight-bold">
              <span>Tổng thành tiền:</span>
              <span class="font-mono">{{ formatMoney(computedTotal) }}</span>
            </div>
            <div class="custom-control custom-checkbox">
              <input id="chkClose" v-model="form.closeSeason" type="checkbox" class="custom-control-input" />
              <label class="custom-control-label" for="chkClose" style="font-weight: 400">
                Kết thúc lứa nuôi & chuyển chuồng sang sát trùng
              </label>
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showOrderModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu đơn bán</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: QR Trace -->
    <div v-if="qrOrder" class="vue-modal-backdrop" @click.self="qrOrder = null">
      <div class="vue-modal-dialog" style="max-width: 400px">
        <div class="vue-modal-header">
          <h5>Truy xuất hồ sơ nuôi (QR)</h5>
          <button class="header-icon-btn" @click="qrOrder = null"><X :size="15" /></button>
        </div>
        <div class="vue-modal-body text-center">
          <div
            class="d-inline-flex flex-column align-items-center justify-content-center mb-2 p-3 border rounded"
            style="background: var(--brand-soft); color: var(--brand-dark)"
          >
            <QrCode :size="84" />
            <strong class="mt-1 font-mono">{{ qrOrder.id }}</strong>
          </div>
          <div class="font-weight-bold">{{ store.farm.name }}</div>
          <div class="text-muted mb-2">{{ qrOrder.productName }}</div>
          <div class="text-left bg-light p-2 border rounded" style="font-size: 12px">
            <div><strong>Ngày xuất:</strong> {{ qrOrder.date }}</div>
            <div><strong>Khách hàng:</strong> {{ qrOrder.customer }}</div>
            <div><strong>Khối lượng:</strong> {{ formatNumber(qrOrder.totalKg, 1) }} kg ({{ formatNumber(qrOrder.qty) }} con)</div>
          </div>
        </div>
        <div class="vue-modal-footer">
          <button class="btn btn-primary btn-sm" @click="qrOrder = null">Đóng</button>
        </div>
      </div>
    </div>
  </div>
</template>
