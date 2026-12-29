import {
  Wifi,
  Monitor,
  Smartphone,
  BatteryCharging,
  Printer,
  Camera,
  Shield,
  HardDrive,
  Cable,
  Cpu,
} from 'lucide-vue-next'

export const LOW_STOCK_THRESHOLD = 50

export function formatRupiah(n) {
  return new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    maximumFractionDigits: 0,
  }).format(n || 0)
}

export function formatDate(iso) {
  if (!iso) return '-'
  return new Date(iso).toLocaleDateString('en-US', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

export function stockBadge(stock) {
  if (stock === 0) return { label: 'Out of Stock', cls: 'danger' }
  if (stock < LOW_STOCK_THRESHOLD) return { label: 'Low Stock', cls: 'warning' }
  return { label: 'In Stock', cls: 'success' }
}

export function reqBadge(status) {
  if (status === 'Approved' || status === 'Completed') return 'success'
  if (status === 'Pending') return 'warning'
  return 'danger'
}

export function getProductVisual(product) {
  const catName = (product?.category?.name || '').toLowerCase()
  const sku = (product?.sku || '').toUpperCase()
  if (catName.includes('router') || catName.includes('network') || sku.startsWith('NET')) {
    return { icon: Wifi, bg: 'linear-gradient(135deg, rgba(0,217,255,0.18), rgba(17,21,27,0.9))', accent: '#00D9FF' }
  }
  if (catName.includes('monitor') || catName.includes('display')) {
    return { icon: Monitor, bg: 'linear-gradient(135deg, rgba(183,255,53,0.16), rgba(17,21,27,0.9))', accent: '#B7FF35' }
  }
  if (catName.includes('tablet') || catName.includes('phone') || catName.includes('smart') || sku.startsWith('TAB')) {
    return { icon: Smartphone, bg: 'linear-gradient(135deg, rgba(155,135,245,0.20), rgba(17,21,27,0.9))', accent: '#9B87F5' }
  }
  if (catName.includes('charger') || catName.includes('power') || catName.includes('ups') || sku.startsWith('CHG') || sku.startsWith('PWR')) {
    return { icon: BatteryCharging, bg: 'linear-gradient(135deg, rgba(255,189,89,0.20), rgba(17,21,27,0.9))', accent: '#FFBD59' }
  }
  if (catName.includes('printer') || catName.includes('scanner') || sku.startsWith('PRT')) {
    return { icon: Printer, bg: 'linear-gradient(135deg, rgba(100,216,179,0.20), rgba(17,21,27,0.9))', accent: '#64D8B3' }
  }
  if (catName.includes('camera') || catName.includes('webcam') || sku.startsWith('CAM')) {
    return { icon: Camera, bg: 'linear-gradient(135deg, rgba(255,101,122,0.20), rgba(17,21,27,0.9))', accent: '#FF657A' }
  }
  if (catName.includes('cctv') || catName.includes('security') || sku.startsWith('SEC')) {
    return { icon: Shield, bg: 'linear-gradient(135deg, rgba(0,217,255,0.16), rgba(17,21,27,0.9))', accent: '#00D9FF' }
  }
  if (catName.includes('storage') || catName.includes('ssd') || catName.includes('hdd')) {
    return { icon: HardDrive, bg: 'linear-gradient(135deg, rgba(183,255,53,0.15), rgba(17,21,27,0.9))', accent: '#B7FF35' }
  }
  if (catName.includes('hub') || catName.includes('dock') || catName.includes('adapter') || sku.startsWith('HUB')) {
    return { icon: Cable, bg: 'linear-gradient(135deg, rgba(255,189,89,0.18), rgba(17,21,27,0.9))', accent: '#FFBD59' }
  }
  return { icon: Cpu, bg: 'linear-gradient(135deg, rgba(183,255,53,0.14), rgba(17,21,27,0.9))', accent: '#B7FF35' }
}

export function exportCsv(filename, headers, rows) {
  const csv = [
    headers.join(','),
    ...rows.map((r) => r.map((v) => `"${String(v ?? '').replace(/"/g, '""')}"`).join(',')),
  ].join('\n')
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}