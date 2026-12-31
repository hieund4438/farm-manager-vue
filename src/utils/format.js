export function formatMoney(val) {
  const num = Number(val || 0)
  return new Intl.NumberFormat('vi-VN').format(Math.round(num)) + ' đ'
}

export function formatShortMoney(val) {
  const num = Number(val || 0)
  const abs = Math.abs(num)
  const sign = num < 0 ? '-' : ''
  if (abs >= 1_000_000_000) return `${sign}${(abs / 1_000_000_000).toFixed(2)} tỷ`
  if (abs >= 1_000_000) return `${sign}${(abs / 1_000_000).toFixed(1)} tr`
  if (abs >= 1_000) return `${sign}${Math.round(abs / 1_000)}k`
  return `${sign}${Math.round(abs)} đ`
}

export function formatNumber(val, decimals = 0) {
  const num = Number(val || 0)
  return new Intl.NumberFormat('vi-VN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  }).format(num)
}

export function todayISO() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

export function daysBetween(startISO, endISO = todayISO()) {
  if (!startISO) return 0
  const s = new Date(startISO)
  const e = new Date(endISO)
  const diff = Math.floor((e - s) / 86400000)
  return Math.max(1, diff + 1)
}
