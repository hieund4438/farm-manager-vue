<script setup>
import { useFarmStore } from '@/stores/farm'
import { Check, Power, Grid } from 'lucide-vue-next'

const store = useFarmStore()
</script>

<template>
  <div>
    <div class="mb-3">
      <h5 class="mb-0 font-weight-bold">Kho ứng dụng mở rộng</h5>
      <small class="text-muted">Bật hoặc tắt các phân hệ theo đúng mô hình chăn nuôi của cơ sở</small>
    </div>

    <div class="row">
      <div v-for="app in store.addons" :key="app.id" class="col-md-6 col-xl-4 mb-3">
        <div class="card mb-0 h-100">
          <div class="card-body d-flex flex-column">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <div class="d-flex align-items-center" style="gap: 10px">
                <span
                  class="menu-tile-icon"
                  style="width: 34px; height: 34px"
                  :style="{ background: app.enabled ? 'var(--brand)' : '#adb5bd' }"
                >
                  <Grid :size="16" />
                </span>
                <div>
                  <strong style="font-size: 13.5px">{{ app.name }}</strong>
                  <div class="text-muted" style="font-size: 11.5px">{{ app.price }}</div>
                </div>
              </div>
              <span class="badge" :class="app.enabled ? 'badge-soft-success' : 'badge-soft-secondary'">
                {{ app.enabled ? 'Đang bật' : 'Chưa cài' }}
              </span>
            </div>

            <p class="text-muted flex-grow-1 mb-3" style="font-size: 12.5px">{{ app.desc }}</p>

            <div class="d-flex justify-content-between align-items-center pt-2 border-top">
              <small class="text-muted">{{ app.core ? 'Ứng dụng mặc định' : 'Ứng dụng mở rộng' }}</small>
              <button v-if="app.core" class="btn btn-default btn-sm" disabled>
                <Check :size="12" /> Đã cài
              </button>
              <button
                v-else
                class="btn btn-sm"
                :class="app.enabled ? 'btn-default' : 'btn-primary'"
                @click="store.toggleAddon(app.id)"
              >
                <Power :size="12" /> {{ app.enabled ? 'Tắt' : 'Cài đặt' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
