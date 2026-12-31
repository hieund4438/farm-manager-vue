<script setup>
import { ref, nextTick } from 'vue'
import { useFarmStore } from '@/stores/farm'
import { Sparkles, X, Send, Bot } from 'lucide-vue-next'

const store = useFarmStore()
const isOpen = ref(false)
const inputText = ref('')
const sending = ref(false)
const messagesEl = ref(null)

const suggestions = [
  'Hạch toán các lứa đang nuôi',
  'Liệt kê lứa nuôi có FCR cao nhất',
  'Kiểm tra tồn kho sắp hết',
  'Tình hình nuôi thế nào?'
]

const messages = ref([
  {
    id: 1,
    role: 'assistant',
    text: 'Xin chào! Mình kết nối trực tiếp với Python Backend (SQLite).\nHỏi mình về FCR, hạch toán lãi lỗ, tồn kho cám hoặc tình hình trang trại hôm nay nhé.'
  }
])

async function sendMessage(text) {
  const q = (text ?? inputText.value).trim()
  if (!q || sending.value) return
  messages.value.push({ id: Date.now(), role: 'user', text: q })
  inputText.value = ''
  sending.value = true
  await nextTick()
  if (messagesEl.value) messagesEl.value.scrollTop = messagesEl.value.scrollHeight

  try {
    const reply = await store.askAi(q)
    messages.value.push({ id: Date.now() + 1, role: 'assistant', text: reply })
  } catch {
    messages.value.push({
      id: Date.now() + 1,
      role: 'assistant',
      text: 'Không gọi được API /data/ai/chat từ Python backend. Hãy kiểm tra server FastAPI đang chạy ở cổng 8000.'
    })
  } finally {
    sending.value = false
    await nextTick()
    if (messagesEl.value) messagesEl.value.scrollTop = messagesEl.value.scrollHeight
  }
}
</script>

<template>
  <button v-if="!isOpen" class="chat-ai-fab" @click="isOpen = true">
    <Sparkles :size="16" />
    <span>Trợ lý AI</span>
  </button>

  <div v-else class="chat-ai-panel">
    <div class="chat-ai-header">
      <div class="d-flex align-items-center" style="gap: 8px">
        <Bot :size="18" />
        <div>
          <div class="font-weight-bold" style="font-size: 13px">Trợ lý trang trại AI</div>
          <div style="font-size: 11px; opacity: 0.85">Dữ liệu trực tiếp từ Python API</div>
        </div>
      </div>
      <button
        class="btn btn-sm p-1 text-white"
        style="background: rgba(255, 255, 255, 0.16); border: none"
        @click="isOpen = false"
      >
        <X :size="15" />
      </button>
    </div>

    <div ref="messagesEl" class="chat-ai-messages">
      <div v-for="m in messages" :key="m.id" class="chat-bubble" :class="m.role">
        {{ m.text }}
      </div>
    </div>

    <div class="chat-suggestions">
      <button v-for="s in suggestions" :key="s" class="chat-chip" @click="sendMessage(s)">
        {{ s }}
      </button>
    </div>

    <form class="chat-ai-input" @submit.prevent="sendMessage()">
      <input
        v-model="inputText"
        class="form-control form-control-sm"
        placeholder="Nhập câu hỏi về trang trại..."
      />
      <button type="submit" class="btn btn-primary btn-sm" :disabled="sending">
        <Send :size="13" />
      </button>
    </form>
  </div>
</template>
