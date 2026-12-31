<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatShortMoney, formatNumber } from '@/utils/format'
import { Plus, ArrowDownToLine, ArrowUpFromLine, AlertTriangle, History, X } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const store = useFarmStore()

const selectedCat = ref(route.params.category || 'all')
const searchName = ref('')
const filterBrand = ref('all')
const activeSubView = ref('stock')

watch(
  () => route.params.category,
  (val) => {
    selectedCat.value = val || 'all'
  }
)

function onCatChange() {
  router.replace(selectedCat.value === 'all' ? '/inventory' : '/inventory/' + selectedCat.value)
}

const brands = computed(() => [...new Set(store.products.map((p) => p.brand))])

const filteredProducts = computed(() =>
  store.products.filter((p) => {
    if (selectedCat.value !== 'all' && p.categoryCode !== selectedCat.value) return false
    if (filterBrand.value !== 'all' && p.brand !== filterBrand.value) return false
    if (searchName.value.trim()) {
      const q = searchName.value.toLowerCase()
      return p.name.toLowerCase().includes(q) || p.code.toLowerCase().includes(q)
    }
    return true
  })
)

const totalInventoryValue = computed(() =>
  filteredProducts.value.reduce((sum, p) => sum + p.stock * p.price, 0)
)

function catName(code) {
  return store.inventoryCategories.find((c) => c.code === code)?.name || code
}

const showAddModal = ref(false)
const txModal = ref(null)

const newProd = ref({
  code: '',
  name: '',
  categoryCode: 'DM000000',
  brand: '',
  unit: 'Kg',
  stock: 0,
  minStock: 100,
  price: 13000
})

const txForm = ref({
  qty: 500,
  unitPrice: 0,
  ref: 'Đại lý Minh Phát',
  createCashflow: true
})

async function submitAddProduct() {
  if (!newProd.value.name.trim()) return
  await store.addProduct(newProd.value)
  newProd.value = { code: '', name: '', categoryCode: 'DM000000', brand: '', unit: 'Kg', stock: 0, minStock: 100, price: 13000 }
  showAddModal.value = false
}

function openTx(product, type) {
  txModal.value = { product, type }
  txForm.value = {
    qty: product.unit === 'Kg' ? 500 : 10,
    unitPrice: product.price,
    ref: type === 'in' ? 'Nhập từ nhà cung cấp' : 'Xuất dùng nội bộ',
    createCashflow: type === 'in'
  }
}

async function submitTx() {
  if (!txModal.value) return
  await store.stockTransaction({
    productId: txModal.value.product.id,
    type: txModal.value.type,
    ...txForm.value
  })
  txModal.value = null
}
</script>

<template>
  <!-- Single Clean Card (exact FarmGo 5466 layout: toolbar + inline-filter table) -->
  <div class="card">
    <div class="card-body">
      <div class="card-toolbar">
        <div style="font-size: 13px; color: #596b8c">
          Có <strong>{{ filteredProducts.length }}</strong> hàng hoá, giá trị kho:
          <strong class="font-mono" style="color: #000">{{ formatMoney(totalInventoryValue) }}</strong>
        </div>

        <div class="d-flex align-items-center" style="gap: 8px">
          <button class="btn btn-outline-primary btn-sm" @click="activeSubView = activeSubView === 'stock' ? 'history' : 'stock'">
            <History :size="13" class="mr-1" />
            {{ activeSubView === 'stock' ? 'Lịch sử xuất nhập' : 'Danh sách hàng hoá' }}
          </button>
          <button class="btn btn-primary btn-sm" @click="showAddModal = true">
            <Plus :size="13" class="mr-1" /> Tạo hàng hoá
          </button>
        </div>
      </div>

      <!-- Table: Stock with inline filters in thead -->
      <div v-if="activeSubView === 'stock'" class="table-responsive">
        <table class="table table-hover">
          <thead class="label-x">
            <tr>
              <th style="min-width: 240px">
                <span class="th-label">Tên hàng hoá</span>
                <input v-model="searchName" class="form-control th-filter" placeholder="Tìm mã hoặc tên hàng..." />
              </th>
              <th style="min-width: 155px">
                <span class="th-label">Loại hàng hóa</span>
                <select v-model="selectedCat" class="form-control th-filter" @change="onCatChange">
                  <option value="all">Tất cả</option>
                  <option v-for="cat in store.inventoryCategories" :key="cat.code" :value="cat.code">{{ cat.name }}</option>
                </select>
              </th>
              <th style="min-width: 145px">
                <span class="th-label">Nhãn hiệu</span>
                <select v-model="filterBrand" class="form-control th-filter">
                  <option value="all">Tất cả</option>
                  <option v-for="b in brands" :key="b" :value="b">{{ b }}</option>
                </select>
              </th>
              <th class="text-right">
                <span class="th-label">Tồn kho</span>
              </th>
              <th class="text-right">
                <span class="th-label">Đơn giá</span>
              </th>
              <th class="text-right">
                <span class="th-label">Giá trị tồn</span>
              </th>
              <th class="text-right" style="width: 140px">
                <span class="th-label">Thao tác</span>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in filteredProducts" :key="p.id">
              <td>
                <strong>{{ p.name }}</strong>
                <span v-if="p.minStock > 0 && p.stock <= p.minStock" class="badge badge-soft-danger ml-1">
                  <AlertTriangle :size="10" /> Sắp hết
                </span>
                <div class="text-muted font-mono" style="font-size: 11px">{{ p.code }}</div>
              </td>
              <td>{{ catName(p.categoryCode) }}</td>
              <td class="text-muted">{{ p.brand }}</td>
              <td class="text-right font-mono">
                <strong>{{ formatNumber(p.stock) }} {{ p.unit }}</strong>
                <div v-if="p.minStock > 0" class="text-muted" style="font-size: 11px">Min: {{ formatNumber(p.minStock) }}</div>
              </td>
              <td class="text-right font-mono">{{ formatMoney(p.price) }}</td>
              <td class="text-right font-mono">{{ formatShortMoney(p.stock * p.price) }}</td>
              <td class="text-right text-nowrap">
                <button class="btn btn-outline-primary btn-sm mr-1" @click="openTx(p, 'in')">
                  <ArrowDownToLine :size="12" /> Nhập
                </button>
                <button class="btn btn-default btn-sm" @click="openTx(p, 'out')">
                  <ArrowUpFromLine :size="12" /> Xuất
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Table: History -->
      <div v-else class="table-responsive">
        <table class="table table-hover table-striped">
          <thead>
            <tr>
              <th>Ngày</th>
              <th>Loại</th>
              <th>Hàng hóa</th>
              <th class="text-right">Số lượng</th>
              <th class="text-right">Giá trị</th>
              <th>Chứng từ / Ghi chú</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in store.stockMovements" :key="m.id">
              <td class="font-mono">{{ m.date }}</td>
              <td>
                <span class="badge" :class="m.type === 'in' ? 'badge-soft-success' : 'badge-soft-warning'">
                  {{ m.type === 'in' ? 'Nhập kho' : 'Xuất kho' }}
                </span>
              </td>
              <td><strong>{{ m.productName }}</strong></td>
              <td class="text-right font-mono font-weight-bold">
                {{ m.type === 'in' ? '+' : '-' }}{{ formatNumber(m.qty) }} {{ m.unit }}
              </td>
              <td class="text-right font-mono">{{ formatMoney(m.cost) }}</td>
              <td class="text-muted">{{ m.ref }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Tạo hàng hoá -->
    <div v-if="showAddModal" class="vue-modal-backdrop" @click.self="showAddModal = false">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>Tạo hàng hoá mới</h5>
          <button class="header-icon-btn" @click="showAddModal = false"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitAddProduct">
          <div class="vue-modal-body">
            <div class="form-group">
              <label>Tên hàng hoá *</label>
              <input v-model="newProd.name" class="form-control" required />
            </div>
            <div class="form-row">
              <div class="form-group col-md-5">
                <label>Mã hàng</label>
                <input v-model="newProd.code" class="form-control" />
              </div>
              <div class="form-group col-md-7">
                <label>Danh mục kho</label>
                <select v-model="newProd.categoryCode" class="form-control">
                  <option v-for="cat in store.inventoryCategories" :key="cat.code" :value="cat.code">{{ cat.name }}</option>
                </select>
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Nhãn hiệu</label>
                <input v-model="newProd.brand" class="form-control" />
              </div>
              <div class="form-group col-md-6">
                <label>Đơn vị tính</label>
                <input v-model="newProd.unit" class="form-control" />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group col-md-4">
                <label>Tồn ban đầu</label>
                <input v-model.number="newProd.stock" type="number" min="0" class="form-control" />
              </div>
              <div class="form-group col-md-4">
                <label>Định mức min</label>
                <input v-model.number="newProd.minStock" type="number" min="0" class="form-control" />
              </div>
              <div class="form-group col-md-4">
                <label>Đơn giá</label>
                <input v-model.number="newProd.price" type="number" min="0" class="form-control" />
              </div>
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="showAddModal = false">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Nhập / Xuất -->
    <div v-if="txModal" class="vue-modal-backdrop" @click.self="txModal = null">
      <div class="vue-modal-dialog">
        <div class="vue-modal-header">
          <h5>{{ txModal.type === 'in' ? 'Nhập kho' : 'Xuất kho nội bộ' }} — {{ txModal.product.name }}</h5>
          <button class="header-icon-btn" @click="txModal = null"><X :size="15" /></button>
        </div>
        <form @submit.prevent="submitTx">
          <div class="vue-modal-body">
            <div class="form-row">
              <div class="form-group col-6">
                <label>Số lượng ({{ txModal.product.unit }}) *</label>
                <input v-model.number="txForm.qty" type="number" min="1" class="form-control" required />
              </div>
              <div class="form-group col-6">
                <label>Đơn giá (VNĐ)</label>
                <input v-model.number="txForm.unitPrice" type="number" min="0" class="form-control" />
              </div>
            </div>
            <div class="form-group">
              <label>Nhà cung cấp / Lý do</label>
              <input v-model="txForm.ref" class="form-control" />
            </div>
            <div v-if="txModal.type === 'in'" class="custom-control custom-checkbox">
              <input id="chkCf2" v-model="txForm.createCashflow" type="checkbox" class="custom-control-input" />
              <label class="custom-control-label" for="chkCf2" style="font-weight: 400">
                Tự động tạo phiếu chi sổ quỹ ({{ formatMoney(txForm.qty * txForm.unitPrice) }})
              </label>
            </div>
          </div>
          <div class="vue-modal-footer">
            <button type="button" class="btn btn-default btn-sm" @click="txModal = null">Bỏ qua</button>
            <button type="submit" class="btn btn-primary btn-sm">Lưu và đóng lại</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
