<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useFarmStore } from '@/stores/farm'
import { Menu, Maximize2, Palette, Bell, CheckCheck } from 'lucide-vue-next'

const emit = defineEmits(['toggle-sidebar', 'toggle-mobile'])
const router = useRouter()
const store = useFarmStore()

const openDrop = ref(null)

const themes = [
  { id: 'teal', name: 'Teal (#019788)', color: '#019788' },
  { id: 'emerald', name: 'Xanh lá', color: '#09ad50' },
  { id: 'blue', name: 'Xanh dương', color: '#2476e0' },
  { id: 'indigo', name: 'Chàm', color: '#5b47d6' },
  { id: 'amber', name: 'Cam đất', color: '#d97706' }
]

function toggleDrop(name) {
  openDrop.value = openDrop.value === name ? null : name
}

function selectTheme(id) {
  store.setTheme(id)
  openDrop.value = null
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen?.()
  } else {
    document.exitFullscreen?.()
  }
}

function openNotif(n) {
  n.read = true
  openDrop.value = null
  if (n.route) router.push(n.route)
}
</script>

<template>
  <header class="page-header">
    <!-- Left: ONLY sidebar toggle + fullscreen (no extra clutter buttons) -->
    <div class="header-tools">
      <button class="header-icon-btn d-none d-lg-inline-flex" title="Thu gọn thanh bên" @click="emit('toggle-sidebar')">
        <Menu :size="17" />
      </button>
      <button class="header-icon-btn d-inline-flex d-lg-none" title="Mở menu" @click="emit('toggle-mobile')">
        <Menu :size="17" />
      </button>
      <button class="header-icon-btn d-none d-lg-inline-flex" title="Toàn màn hình" @click="toggleFullscreen">
        <Maximize2 :size="15" />
      </button>
    </div>

    <!-- Right: Palette + Notifications + User profile -->
    <div class="user-nav">
      <div class="header-popover-wrap">
        <button class="header-icon-btn" title="Màu chủ đề" @click="toggleDrop('theme')">
          <Palette :size="16" />
        </button>
        <div v-if="openDrop === 'theme'" class="header-dropdown">
          <div class="drop-title">Màu chủ đề</div>
          <div class="p-3 d-flex align-items-center" style="gap: 10px">
            <button
              v-for="t in themes"
              :key="t.id"
              :title="t.name"
              style="width: 26px; height: 26px; border-radius: 50%; border: 2px solid transparent; cursor: pointer"
              :style="{
                background: t.color,
                borderColor: store.farm.theme === t.id ? '#222' : 'transparent',
                boxShadow: store.farm.theme === t.id ? 'inset 0 0 0 2px #fff' : 'none'
              }"
              @click="selectTheme(t.id)"
            />
          </div>
        </div>
      </div>

      <div class="header-popover-wrap">
        <button class="header-icon-btn" title="Thông báo" @click="toggleDrop('notif')">
          <Bell :size="16" />
          <span v-if="store.unreadNotifications" class="notif-count-badge">
            {{ store.unreadNotifications }}
          </span>
        </button>
        <div v-if="openDrop === 'notif'" class="header-dropdown" style="width: 310px">
          <div class="drop-title">
            <span>Thông báo</span>
            <button class="btn btn-sm btn-link p-0" @click="store.markAllNotificationsRead">
              <CheckCheck :size="13" /> Đọc hết
            </button>
          </div>
          <div style="max-height: 280px; overflow-y: auto">
            <div
              v-for="n in store.notifications"
              :key="n.id"
              class="px-3 py-2 border-bottom"
              style="cursor: pointer"
              :style="{ background: n.read ? '#fff' : 'var(--brand-soft)' }"
              @click="openNotif(n)"
            >
              <div class="font-weight-bold" style="font-size: 12.5px">{{ n.title }}</div>
              <div class="text-muted" style="font-size: 11.5px">{{ n.detail }}</div>
              <small class="text-muted">{{ n.time }}</small>
            </div>
          </div>
        </div>
      </div>

      <button class="user-profile-btn" @click="router.push('/settings')">
        <span class="thumbnail-user">HN</span>
        <div class="user-nav__info d-none d-sm-block">
          <strong>{{ store.farm.owner }}</strong>
          <span>Chủ sở hữu</span>
        </div>
      </button>
    </div>
  </header>
</template>
