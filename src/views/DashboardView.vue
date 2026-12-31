<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import { formatMoney, formatShortMoney, formatNumber } from '@/utils/format'
import {
  Wheat,
  Stethoscope,
  Thermometer,
  ClipboardList,
  Bird,
  Scale,
  CalendarCheck,
  Truck,
  HeartCrack,
  BellRing,
  CheckCircle2,
  Circle,
  X,
  ChevronRight
} from 'lucide-vue-next'

const router = useRouter()
const store = useFarmStore()

// Row 1: Exact 4 Shortcuts matching window.Shortcuts in options.js
const shortcuts = [
  { id: 'meal', title: 'Ghi cám', desc: 'Quản lý thức ăn', path: '/daily/meal', color: '#795548', icon: Wheat },
  { id: 'health', title: 'Vật nuôi', desc: 'Chỉ số sức khỏe', path: '/daily/health', color: '#57709e', icon: Stethoscope },
  { id: 'environment', title: 'Môi trường', desc: 'Chỉ số môi trường nuôi', path: '/daily/environment', color: '#00bcd4', icon: Thermometer },
  { id: 'todo', title: 'Ghi công việc', desc: 'Thuốc & chất xử lý', path: '/daily/todo', color: '#8bc34a', icon: ClipboardList }
]

const completedSteps = computed(() => store.onboardingSteps.filter((s) => s.completed).length)
const onboardingPct = computed(() =>
  store.onboardingSteps.length ? Math.round((completedSteps.value / store.onboardingSteps.length) * 100) : 0
)

const totalHarvestQty = computed(() => store.orders.reduce((s, o) => s + o.qty, 0))
const alertsList = computed(() => {
  const list = []
  for (const p of store.lowStockProducts) {
    list.push({
      id: 'low-' + p.id,
      level: 'danger',
      title: `Tồn kho thấp: ${p.name}`,
      desc: `Còn ${formatNumber(p.stock)} / định mức ${formatNumber(p.minStock)} ${p.unit}`,
      route: '/inventory/' + p.categoryCode
    })
  }
  for (const m of store.pondMetrics) {
    if (m.daysLeft <= 7) {
      list.push({
        id: 'harv-' + m.pond.id,
        level: 'warning',
        title: `${m.pond.name} sắp đến ngày thu hoạch`,
        desc: `Còn ${m.daysLeft} ngày · TB ${m.season.avgWeightKg} kg (${formatNumber(m.season.currentQty)} con)`,
        route: '/areas'
      })
    }
    if (m.fcr > 2.0) {
      list.push({
        id: 'fcr-' + m.pond.id,
        level: 'warning',
        title: `FCR cao tại ${m.pond.name} (${m.fcr})`,
        desc: `${m.season.breed} · Đã ăn ${formatNumber(m.season.feedConsumedKg)} kg cám`,
        route: '/reports'
      })
    }
  }
  return list
})

// RecentFinance 4 tabs matching FarmGo widget/finance-activities
const financeTab = ref('order')
const financeTabs = [
  { key: 'invoice', label: 'Hóa đơn nhập' },
  { key: 'order', label: 'Bán hàng' },
  { key: 'expense', label: 'Phiếu chi' },
  { key: 'income', label: 'Phiếu thu' }
]

const financeRows = computed(() => {
  if (financeTab.value === 'invoice') {
    return store.stockMovements
      .filter((m) => m.type === 'in')
      .map((m) => ({ id: m.id, title: m.productName, sub: `${m.date} · ${m.ref}`, amount: m.cost }))
  }
  if (financeTab.value === 'order') {
    return store.orders.map((o) => ({
      id: o.id,
      title: `${o.customer} — ${o.productName}`,
      sub: `${o.date} · ${formatNumber(o.totalKg, 1)} kg`,
      amount: o.totalAmount
    }))
  }
  if (financeTab.value === 'expense') {
    return store.cashflows
      .filter((c) => c.type === 'expense')
      .map((c) => ({ id: c.id, title: `${c.category} (${c.target})`, sub: `${c.date} · ${c.fund}`, amount: c.amount }))
  }
  return store.cashflows
    .filter((c) => c.type === 'income')
    .map((c) => ({ id: c.id, title: `${c.category} (${c.target})`, sub: `${c.date} · ${c.fund}`, amount: c.amount }))
})

// Dual-axis SVG chart (Feed Bar #019788 + Loss Line #e2495b)
const chartW = 540
const chartH = 170
const padL = 38
const padR = 28
const padT = 16
const padB = 24

const maxFeed = computed(() => Math.max(500, ...store.seasonTrend.map((p) => p.feed_kg)) * 1.15)
const maxLoss = computed(() => Math.max(6, ...store.seasonTrend.map((p) => p.loss_qty)) + 2)

const chartBars = computed(() => {
  const pts = store.seasonTrend
  if (!pts.length) return []
  const plotW = chartW - padL - padR
  const plotH = chartH - padT - padB
  const step = plotW / pts.length
  const barW = Math.min(34, step * 0.46)
  return pts.map((p, i) => {
    const cx = padL + step * i + step / 2
    const h = (p.feed_kg / maxFeed.value) * plotH
    const y = padT + plotH - h
    const ly = padT + plotH - (p.loss_qty / maxLoss.value) * plotH
    return { ...p, x: cx - barW / 2, y, w: barW, h, cx, ly }
  })
})

const lossLinePath = computed(() =>
  chartBars.value.map((b, i) => `${i === 0 ? 'M' : 'L'} ${b.cx} ${b.ly}`).join(' ')
)
</script>

<template>
  <div>
    <!-- ROW 1: 4 Equal-Width Shortcuts (exact order: Ghi cám | Vật nuôi | Môi trường | Ghi công việc) -->
    <div class="shortcuts-row">
      <div
        v-for="sc in shortcuts"
        :key="sc.id"
        class="card card-shortcut"
        :class="'card-shortcut--' + sc.id"
        @click="router.push(sc.path)"
      >
        <a href="javascript:void(0)" @click.prevent>
          <span class="shortcut-circle" :style="{ backgroundColor: sc.color }">
            <component :is="sc.icon" :size="17" />
          </span>
          <div class="shortcut-text">
            {{ sc.title }}
            <span>{{ sc.desc }}</span>
          </div>
        </a>
      </div>
    </div>

    <!-- ROW 2: SetupSteps (collapsible compact checklist) -->
    <div v-if="store.farm.showOnboarding && store.onboardingSteps.length" class="card mb-3">
      <div class="card-body py-2 px-3">
        <div class="d-flex align-items-center justify-content-between mb-2">
          <div class="d-flex align-items-center flex-wrap" style="gap: 10px">
            <strong style="font-size: 13px">Hướng dẫn thiết lập trang trại</strong>
            <span class="badge badge-soft-primary">{{ completedSteps }}/{{ store.onboardingSteps.length }} ({{ onboardingPct }}%)</span>
            <div class="progress" style="width: 130px">
              <div class="progress-bar" :style="{ width: onboardingPct + '%' }" />
            </div>
          </div>
          <button class="header-icon-btn" style="width: 24px; height: 24px" @click="store.dismissOnboarding()">
            <X :size="13" />
          </button>
        </div>
        <div class="setup-steps-inline">
          <a
            v-for="step in store.onboardingSteps"
            :key="step.id"
            href="javascript:void(0)"
            class="setup-step-item"
            :class="{ completed: step.completed }"
            @click.prevent="router.push(step.route)"
          >
            <CheckCircle2 v-if="step.completed" :size="14" style="color: var(--brand); flex-shrink: 0" />
            <Circle v-else :size="14" style="color: #adb5bd; flex-shrink: 0" />
            <span>{{ step.name }}</span>
          </a>
        </div>
      </div>
    </div>

    <!-- ROW 3: DashboardKpis (6 compact TrendCards) -->
    <div class="trend-cards">
      <div class="trend-card">
        <div class="trend-card-icon" style="background: #e6f5f3; color: #019788"><Bird :size="15" /></div>
        <div>
          <div class="trend-card-label">Tổng đàn</div>
          <div class="trend-card-value">{{ formatNumber(store.totalCurrentAnimals) }}</div>
          <div class="trend-card-hint">{{ store.activePonds.length }} chuồng đang nuôi</div>
        </div>
      </div>

      <div class="trend-card">
        <div class="trend-card-icon" style="background: #e1effe; color: #2476e0"><Scale :size="15" /></div>
        <div>
          <div class="trend-card-label">Sinh khối</div>
          <div class="trend-card-value">{{ formatNumber(store.totalBiomassKg) }} kg</div>
          <div class="trend-card-hint">FCR {{ store.averageFcr }}</div>
        </div>
      </div>

      <div class="trend-card">
        <div class="trend-card-icon" style="background: #dff5e6; color: #16794c"><CalendarCheck :size="15" /></div>
        <div>
          <div class="trend-card-label">Dự kiến thu 30 ngày</div>
          <div class="trend-card-value">{{ formatNumber(store.forecast30Qty) }}</div>
          <div class="trend-card-hint">Con đạt tuổi xuất</div>
        </div>
      </div>

      <div class="trend-card">
        <div class="trend-card-icon" style="background: #e0f2fe; color: #0284c7"><Truck :size="15" /></div>
        <div>
          <div class="trend-card-label">Đã thu hoạch</div>
          <div class="trend-card-value">{{ formatNumber(totalHarvestQty) }} con</div>
          <div class="trend-card-hint">{{ store.orders.length }} đơn bán</div>
        </div>
      </div>

      <div class="trend-card">
        <div class="trend-card-icon" style="background: #fce2e5; color: #e2495b"><HeartCrack :size="15" /></div>
        <div>
          <div class="trend-card-label">Hao hụt</div>
          <div class="trend-card-value">{{ formatNumber(store.totalDeadQty) }}</div>
          <div class="trend-card-hint">{{ store.lossRatePct }}% đàn</div>
        </div>
      </div>

      <div class="trend-card">
        <div class="trend-card-icon" style="background: #fdf2d0; color: #b45309"><BellRing :size="15" /></div>
        <div>
          <div class="trend-card-label">Cảnh báo</div>
          <div class="trend-card-value">{{ alertsList.length }}</div>
          <div class="trend-card-hint">Kho & đàn nuôi</div>
        </div>
      </div>
    </div>

    <!-- ROW 4: WidgetTotal — col-lg-5 Tổng đàn (card-animals) + col-lg-7 Tiêu thụ cám & hao hụt -->
    <div class="row">
      <div class="col-lg-5 pb-3">
        <div class="card card-animals mb-0 h-100">
          <div class="card-body">
            <div class="card-title-clean mb-2">Tổng đàn</div>
            <div style="height: 170px; overflow-y: auto; overflow-x: hidden">
              <div v-if="store.pondMetrics.length" class="selectList">
                <div
                  v-for="m in store.pondMetrics"
                  :key="m.pond.id"
                  class="selectItem justify-content-between"
                  @click="router.push('/areas')"
                >
                  <div class="selectItemContent">
                    <span class="empty-thumbnail">{{ m.season.breed.slice(0, 2) }}</span>
                    <div>
                      <div class="font-weight-bold" style="color: #2b2b2b">{{ m.season.breed }}</div>
                      <div>
                        <span>Tổng đàn: </span>
                        <strong class="font-mono">{{ formatNumber(m.season.currentQty) }} Con</strong>
                        <span class="text-secondary ml-1">~ {{ formatNumber(m.totalBiomassKg) }} Kg</span>
                      </div>
                    </div>
                  </div>
                  <div class="text-right" style="font-size: 12px">
                    <div>Hao hụt: <strong class="font-mono">{{ m.season.deadQty }}</strong></div>
                    <div>Chuồng: <strong class="font-mono">{{ m.pond.name }}</strong></div>
                  </div>
                </div>
              </div>
              <div v-else class="alert alert-info mt-2 mb-0">Chưa có vật nuôi.</div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-7 pb-3">
        <div class="card mb-0 h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <div class="card-title-clean">Tiêu thụ cám & hao hụt</div>
              <a href="javascript:void(0)" class="text-muted" style="font-size: 12px" @click.prevent="router.push('/reports')">
                7 ngày gần nhất <ChevronRight :size="13" />
              </a>
            </div>
            <svg :viewBox="`0 0 ${chartW} ${chartH}`" style="width: 100%; height: 170px; display: block">
              <g v-for="step in 4" :key="step">
                <line
                  :x1="padL"
                  :x2="chartW - padR"
                  :y1="padT + ((chartH - padT - padB) / 4) * (step - 1)"
                  :y2="padT + ((chartH - padT - padB) / 4) * (step - 1)"
                  stroke="#eef1f5"
                  stroke-dasharray="3,3"
                />
              </g>
              <line :x1="padL" :x2="chartW - padR" :y1="chartH - padB" :y2="chartH - padB" stroke="#dce2e8" />

              <g v-for="b in chartBars" :key="b.label">
                <rect :x="b.x" :y="b.y" :width="b.w" :height="b.h" rx="2" fill="#019788" fill-opacity="0.88">
                  <title>{{ b.label }}: {{ b.feed_kg }} kg cám · {{ b.loss_qty }} con hao hụt</title>
                </rect>
                <text :x="b.cx" :y="b.y - 4" text-anchor="middle" font-size="10" fill="#596b8c">{{ Math.round(b.feed_kg) }}</text>
                <text :x="b.cx" :y="chartH - 6" text-anchor="middle" font-size="10.5" fill="#596b8c">{{ b.label }}</text>
              </g>

              <path v-if="lossLinePath" :d="lossLinePath" fill="none" stroke="#e2495b" stroke-width="2" />
              <g v-for="b in chartBars" :key="'dot-' + b.label">
                <circle :cx="b.cx" :cy="b.ly" r="3.2" fill="#fff" stroke="#e2495b" stroke-width="2" />
              </g>
            </svg>
          </div>
        </div>
      </div>
    </div>

    <!-- ROW 5: col-xl-8 DashboardSeasons + col-xl-4 DashboardAlerts -->
    <div class="row">
      <div class="col-xl-8 pb-3">
        <div class="card mb-0 h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <div class="card-title-clean">So sánh các lứa nuôi</div>
              <a href="javascript:void(0)" style="font-size: 12px" @click.prevent="router.push('/reports')">
                Xem báo cáo <ChevronRight :size="13" />
              </a>
            </div>
            <div class="table-responsive">
              <table class="table table-striped table-hover">
                <thead>
                  <tr>
                    <th>Chuồng / Lứa</th>
                    <th class="text-right">Ngày tuổi</th>
                    <th class="text-right">Hiện tại</th>
                    <th class="text-right">TB (kg)</th>
                    <th class="text-right">Cám (kg)</th>
                    <th class="text-right">FCR</th>
                    <th class="text-right">Dự kiến xuất</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="m in store.pondMetrics" :key="m.pond.id">
                    <td>
                      <strong>{{ m.pond.name }}</strong>
                      <span class="text-muted ml-1">({{ m.season.breed }})</span>
                    </td>
                    <td class="text-right font-mono">{{ m.season.ageDays }}</td>
                    <td class="text-right font-mono">{{ formatNumber(m.season.currentQty) }}</td>
                    <td class="text-right font-mono">{{ m.season.avgWeightKg }}</td>
                    <td class="text-right font-mono">{{ formatNumber(m.season.feedConsumedKg) }}</td>
                    <td class="text-right">
                      <span class="badge font-mono" :class="m.fcr <= 1.7 ? 'badge-soft-success' : m.fcr <= 2.0 ? 'badge-soft-warning' : 'badge-soft-danger'">
                        {{ m.fcr }}
                      </span>
                    </td>
                    <td class="text-right font-mono text-muted">Còn {{ m.daysLeft }} ngày</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="col-xl-4 pb-3">
        <div class="card mb-0 h-100">
          <div class="card-body">
            <div class="card-title-clean mb-2">Cảnh báo cần chú ý</div>
            <div v-if="alertsList.length" class="list-group list-group-flush">
              <a
                v-for="a in alertsList"
                :key="a.id"
                href="javascript:void(0)"
                class="list-group-item list-group-item-action px-2 py-2"
                @click.prevent="router.push(a.route)"
              >
                <div class="d-flex justify-content-between align-items-center">
                  <strong style="font-size: 12.5px" :class="a.level === 'danger' ? 'text-danger' : 'text-dark'">
                    {{ a.title }}
                  </strong>
                  <span class="badge" :class="a.level === 'danger' ? 'badge-soft-danger' : 'badge-soft-warning'">
                    {{ a.level === 'danger' ? 'Khẩn' : 'Lưu ý' }}
                  </span>
                </div>
                <div class="text-muted" style="font-size: 11.5px">{{ a.desc }}</div>
              </a>
            </div>
            <div v-else class="text-muted text-center py-4">Không có cảnh báo bất thường.</div>
          </div>
        </div>
      </div>
    </div>

    <!-- ROW 6: col-md-7 ProductStatistic (Các hàng hóa sử dụng) + col-md-5 RecentFinance (Giao dịch gần đây 4 tabs) -->
    <div class="row">
      <div class="col-md-7 pb-3">
        <div class="card mb-0 h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div class="card-title-clean">Các hàng hoá sử dụng & Cơ cấu chi phí</div>
              <span class="font-mono font-weight-bold" style="color: var(--brand)">
                {{ formatMoney(store.totalSeasonCost) }}
              </span>
            </div>
            <div class="row">
              <div class="col-sm-6">
                <div v-for="item in store.costBreakdown" :key="item.key" class="mb-2">
                  <div class="d-flex justify-content-between" style="font-size: 12px">
                    <span>{{ item.label }}</span>
                    <strong class="font-mono">{{ item.pct }}%</strong>
                  </div>
                  <div class="progress mt-1">
                    <div class="progress-bar" :style="{ width: item.pct + '%', backgroundColor: item.color }" />
                  </div>
                </div>
              </div>
              <div class="col-sm-6">
                <table class="table table-sm mb-0">
                  <thead>
                    <tr>
                      <th>Vật tư tiêu hao</th>
                      <th class="text-right">SL</th>
                      <th class="text-right">Giá trị</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="p in store.topProductsUsed" :key="p.name">
                      <td style="font-size: 12px">{{ p.name }}</td>
                      <td class="text-right font-mono text-nowrap">{{ formatNumber(p.qty) }} {{ p.unit }}</td>
                      <td class="text-right font-mono text-nowrap">{{ formatShortMoney(p.cost) }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-5 pb-3">
        <div class="card card-nav mb-0 h-100">
          <div class="card-body pb-2">
            <div class="card-title-clean mb-2">Giao dịch gần đây</div>
          </div>
          <ul class="nav nav-justified finance-tabs">
            <li v-for="tab in financeTabs" :key="tab.key" class="nav-item">
              <a
                href="javascript:void(0)"
                class="nav-link"
                :class="{ active: financeTab === tab.key }"
                @click.prevent="financeTab = tab.key"
              >
                {{ tab.label }}
              </a>
            </li>
          </ul>
          <div class="card-body pt-2" style="max-height: 210px; overflow-y: auto">
            <div v-if="financeRows.length" class="list-group list-group-flush">
              <div
                v-for="r in financeRows"
                :key="r.id"
                class="list-group-item px-1 py-2 d-flex justify-content-between align-items-center"
              >
                <div style="min-width: 0; padding-right: 8px">
                  <div class="font-weight-bold text-truncate" style="font-size: 12.5px">{{ r.title }}</div>
                  <small class="text-muted">{{ r.sub }}</small>
                </div>
                <strong class="font-mono text-nowrap" style="font-size: 12.5px">
                  {{ formatMoney(r.amount) }}
                </strong>
              </div>
            </div>
            <div v-else class="text-center text-muted py-4">Chưa có giao dịch.</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
