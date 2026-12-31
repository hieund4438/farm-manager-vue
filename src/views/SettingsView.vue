<script setup>
import { ref, watch } from 'vue'
import { useFarmStore } from '@/stores/farm'
import { RotateCcw, Save } from 'lucide-vue-next'

const store = useFarmStore()

const name = ref(store.farm.name)
const owner = ref(store.farm.owner)
const phone = ref(store.farm.phone)

watch(
  () => store.farm,
  (f) => {
    name.value = f.name
    owner.value = f.owner
    phone.value = f.phone
  },
  { deep: true }
)

const themes = [
  { id: 'teal', name: 'Teal (#019788)', color: '#019788' },
  { id: 'emerald', name: 'Xanh lá', color: '#09ad50' },
  { id: 'blue', name: 'Xanh dương', color: '#2476e0' },
  { id: 'indigo', name: 'Chàm', color: '#5b47d6' },
  { id: 'amber', name: 'Cam đất', color: '#d97706' }
]

async function saveProfile() {
  await store.updateFarm({ name: name.value, owner: owner.value, phone: phone.value })
}
</script>

<template>
  <div>
    <div class="mb-3">
      <h5 class="mb-0 font-weight-bold">Thiết lập chung</h5>
      <small class="text-muted">Thông tin dịch vụ, giao diện và quản lý dữ liệu SQLite (Python backend)</small>
    </div>

    <div class="row">
      <div class="col-lg-6 mb-3">
        <div class="card mb-0">
          <div class="card-header">
            <h5 class="card-title-bar">Thông tin cơ sở</h5>
          </div>
          <form class="card-body" @submit.prevent="saveProfile">
            <div class="form-group">
              <label>Tên cơ sở / trang trại</label>
              <input v-model="name" class="form-control" required />
            </div>
            <div class="form-row">
              <div class="form-group col-md-6">
                <label>Chủ sở hữu</label>
                <input v-model="owner" class="form-control" required />
              </div>
              <div class="form-group col-md-6">
                <label>Số điện thoại</label>
                <input v-model="phone" class="form-control" />
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">
              <Save :size="13" /> Lưu thông tin
            </button>
          </form>
        </div>
      </div>

      <div class="col-lg-6 mb-3">
        <div class="card mb-0">
          <div class="card-header">
            <h5 class="card-title-bar">Màu chủ đề & Dữ liệu mẫu</h5>
          </div>
          <div class="card-body">
            <label class="d-block mb-2">Chọn màu giao diện</label>
            <div class="d-flex flex-wrap mb-4" style="gap: 6px">
              <button
                v-for="t in themes"
                :key="t.id"
                class="btn btn-sm d-inline-flex align-items-center"
                :class="store.farm.theme === t.id ? 'btn-primary' : 'btn-default'"
                style="gap: 6px"
                @click="store.setTheme(t.id)"
              >
                <span style="width: 11px; height: 11px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.2)" :style="{ background: t.color }" />
                {{ t.name }}
              </button>
            </div>

            <div class="border-top pt-3">
              <label class="d-block">Dữ liệu cơ sở (backend/farm.db)</label>
              <p class="text-muted mb-2" style="font-size: 12px">
                Mọi thao tác nhập đàn, ghi cám, kho, bán hàng và sổ quỹ đều lưu thật vào SQLite qua FastAPI.
              </p>
              <button class="btn btn-outline-danger btn-sm" @click="store.resetDemoData()">
                <RotateCcw :size="13" /> Khôi phục dữ liệu mẫu SQLite
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
