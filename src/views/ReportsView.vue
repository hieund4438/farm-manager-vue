<script setup>
import { computed } from 'vue'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatShortMoney, formatNumber } from '@/utils/format'
import { Download } from 'lucide-vue-next'

const store = useFarmStore()

const totals = computed(() => {
  const list = store.pondMetrics
  const cost = list.reduce((s, m) => s + m.totalCost, 0)
  const revenue = list.reduce((s, m) => s + m.estRevenue, 0)
  const biomass = list.reduce((s, m) => s + m.totalBiomassKg, 0)
  const feed = list.reduce((s, m) => s + m.season.feedConsumedKg, 0)
  return {
    cost,
    revenue,
    profit: revenue - cost,
    biomass,
    feed,
    costPerKg: biomass > 0 ? Math.round(cost / biomass) : 0
  }
})

function exportCsv() {
  const headers = ['Chuong', 'MaLua', 'Giong', 'NgayTuoi', 'TyLeSong(%)', 'Cam(kg)', 'SinhKhoi(kg)', 'FCR', 'GiaThanh/kg', 'TongChiPhi', 'DoanhThuDK', 'LaiDK']
  const rows = store.pondMetrics.map((m) => [
    m.pond.name,
    m.season.code,
    m.season.breed,
    m.season.ageDays,
    m.survivalRate,
    m.season.feedConsumedKg,
    m.totalBiomassKg,
    m.fcr,
    m.costPerKg,
    m.totalCost,
    m.estRevenue,
    m.estProfit
  ])
  const csv = '\uFEFF' + [headers, ...rows].map((r) => r.join(',')).join('\n')
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'bao-cao-hach-toan-lua-nuoi.csv'
  a.click()
  URL.revokeObjectURL(url)
  store.notify('Đã xuất báo cáo CSV')
}
</script>

<template>
  <div>
    <div class="d-flex justify-content-between align-items-center flex-wrap mb-3" style="gap: 10px">
      <div>
        <h5 class="mb-0 font-weight-bold">Báo cáo hạch toán chăn nuôi</h5>
        <small class="text-muted">Phân tích FCR, giá thành sản xuất và lợi nhuận dự kiến từng lứa nuôi</small>
      </div>
      <button class="btn btn-primary btn-sm" @click="exportCsv">
        <Download :size="13" /> Xuất file CSV
      </button>
    </div>

    <div class="row mb-1">
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Tổng sinh khối đang nuôi</small>
          <strong class="font-mono" style="font-size: 18px">{{ formatNumber(totals.biomass) }} kg</strong>
          <small class="text-muted">Cám: {{ formatNumber(totals.feed) }} kg</small>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Giá thành bình quân</small>
          <strong class="font-mono" style="font-size: 18px">{{ formatMoney(totals.costPerKg) }}/kg</strong>
          <small class="text-muted">FCR toàn trại: {{ store.averageFcr }}</small>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Doanh thu dự kiến</small>
          <strong class="font-mono" style="font-size: 18px; color: var(--brand)">{{ formatShortMoney(totals.revenue) }}</strong>
          <small class="text-muted">Chi phí: {{ formatShortMoney(totals.cost) }}</small>
        </div>
      </div>
      <div class="col-6 col-lg-3 mb-3">
        <div class="card mb-0 p-3">
          <small class="text-muted">Lợi nhuận ròng dự kiến</small>
          <strong class="font-mono" style="font-size: 18px" :class="totals.profit >= 0 ? 'text-success' : 'text-danger'">
            {{ formatShortMoney(totals.profit) }}
          </strong>
          <small class="text-muted">Biên LN: {{ totals.revenue ? Math.round((totals.profit / totals.revenue) * 100) : 0 }}%</small>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h5 class="card-title-bar">Bảng hạch toán chi tiết các lứa đang nuôi</h5>
      </div>
      <div class="table-responsive">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th>Chuồng / Lứa</th>
              <th>Giống</th>
              <th class="text-right">Ngày tuổi</th>
              <th class="text-right">Tỷ lệ sống</th>
              <th class="text-right">Cám (kg)</th>
              <th class="text-right">Sinh khối</th>
              <th class="text-right">FCR</th>
              <th class="text-right">Giá thành/kg</th>
              <th class="text-right">Tổng chi phí</th>
              <th class="text-right">DT dự kiến</th>
              <th class="text-right">Lãi/Lỗ DK</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in store.pondMetrics" :key="m.pond.id">
              <td>
                <strong>{{ m.pond.name }}</strong>
                <div class="text-muted" style="font-size: 11px">{{ m.season.code }}</div>
              </td>
              <td>{{ m.season.breed }}</td>
              <td class="text-right font-mono">{{ m.season.ageDays }}/{{ m.season.targetDays }}</td>
              <td class="text-right font-mono">
                {{ m.survivalRate }}%
                <div class="text-muted" style="font-size: 11px">{{ formatNumber(m.season.currentQty) }}/{{ formatNumber(m.season.initialQty) }}</div>
              </td>
              <td class="text-right font-mono">{{ formatNumber(m.season.feedConsumedKg) }}</td>
              <td class="text-right font-mono">{{ formatNumber(m.totalBiomassKg) }} kg</td>
              <td class="text-right">
                <span class="badge font-mono" :class="m.fcr <= 1.7 ? 'badge-soft-success' : m.fcr <= 2.0 ? 'badge-soft-warning' : 'badge-soft-danger'">
                  {{ m.fcr }}
                </span>
              </td>
              <td class="text-right font-mono">{{ formatMoney(m.costPerKg) }}</td>
              <td class="text-right font-mono">{{ formatShortMoney(m.totalCost) }}</td>
              <td class="text-right font-mono">{{ formatShortMoney(m.estRevenue) }}</td>
              <td class="text-right font-mono font-weight-bold" :class="m.estProfit >= 0 ? 'text-success' : 'text-danger'">
                {{ formatShortMoney(m.estProfit) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
