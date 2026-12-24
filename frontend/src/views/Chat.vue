<template>
  <div class="chat-page">
    <el-card shadow="never" class="chat-card">
      <template #header>
        <div class="chat-header">
          <div class="chat-header-left">
            <el-icon size="22" color="#667eea"><ChatDotRound /></el-icon>
            <span class="chat-title">课程智能问答</span>
            <el-tag size="small" type="info" effect="plain">AI 助手</el-tag>
          </div>
          <el-button
            text
            type="danger"
            :icon="Delete"
            :disabled="loading || messages.length === 0"
            @click="handleClear"
          >
            清空对话
          </el-button>
        </div>
      </template>

      <!-- 消息区域 -->
      <div ref="messageListRef" class="message-list">
        <!-- 欢迎 / 空状态 -->
        <div v-if="messages.length === 0" class="chat-empty">
          <el-icon size="56" color="#c0c4cc"><ChatDotRound /></el-icon>
          <p class="empty-title">你好，我是校园课程助手</p>
          <p class="empty-desc">可以帮你查询课表、课程安排，试试下面的问题吧：</p>
          <div class="suggestion-list">
            <div
              v-for="q in suggestions"
              :key="q"
              class="suggestion-item"
              @click="handleSuggestion(q)"
            >
              {{ q }}
            </div>
          </div>
        </div>

        <!-- 消息气泡 -->
        <div
          v-for="(msg, index) in messages"
          :key="index"
          :class="['message-row', msg.role]"
        >
          <el-avatar
            :size="36"
            :icon="msg.role === 'user' ? User : Service"
            :class="msg.role === 'user' ? 'avatar-user' : 'avatar-assistant'"
          />
          <div class="message-bubble">
            <div class="message-content">{{ msg.content }}</div>
          </div>
        </div>

        <!-- 等待回复 -->
        <div v-if="loading" class="message-row assistant">
          <el-avatar :size="36" :icon="Service" class="avatar-assistant" />
          <div class="message-bubble">
            <div class="typing">
              <span class="dot" />
              <span class="dot" />
              <span class="dot" />
              <span class="typing-text">正在思考中…</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="question"
          type="textarea"
          :rows="2"
          :maxlength="2000"
          show-word-limit
          resize="none"
          placeholder="输入你的问题，例如：我今天有什么课？（Enter 发送，Shift+Enter 换行）"
          :disabled="loading"
          @keydown.enter.exact.prevent="handleSend"
        />
        <el-button
          type="primary"
          class="send-btn"
          :icon="Promotion"
          :loading="loading"
          :disabled="!question.trim()"
          @click="handleSend"
        >
          发送
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ChatDotRound, Delete, Promotion, User, Service } from '@element-plus/icons-vue'
import { sendChatMessage } from '@/api/chat'

const MAX_HISTORY = 20

// 聊天记录按用户隔离，换账号登录不会看到别人的对话
const getStorageKey = () => {
  let userId = 'guest'
  try {
    userId = JSON.parse(localStorage.getItem('user') || '{}').id ?? 'guest'
  } catch {
    // user 信息损坏时按 guest 处理
  }
  return `chat_messages:${userId}`
}

const suggestions = [
  '我今天有什么课？',
  '我明天有哪些课？',
  '帮我看看这周的课程安排',
  '我一共有几门课？'
]

const question = ref('')
const loading = ref(false)
const messages = ref([])
const messageListRef = ref(null)

onMounted(() => {
  // 清理旧版本未按用户隔离的全局缓存
  sessionStorage.removeItem('chat_messages')
  sessionStorage.removeItem('chat_messages_v2')

  // 恢复当前用户本次会话中的历史对话，切换页面不丢失
  try {
    const saved = sessionStorage.getItem(getStorageKey())
    if (saved) {
      messages.value = JSON.parse(saved)
      scrollToBottom()
    }
  } catch {
    sessionStorage.removeItem(getStorageKey())
  }
})

const saveMessages = () => {
  sessionStorage.setItem(getStorageKey(), JSON.stringify(messages.value))
}

const scrollToBottom = () => {
  nextTick(() => {
    const el = messageListRef.value
    if (el) {
      el.scrollTop = el.scrollHeight
    }
  })
}

const handleSuggestion = (q) => {
  question.value = q
  handleSend()
}

const handleSend = async () => {
  const text = question.value.trim()
  if (!text || loading.value) return

  // 历史消息：本次提问之前的对话，最多取最近20条，内容截断到4000字
  const history = messages.value.slice(-MAX_HISTORY).map((m) => ({
    role: m.role,
    content: m.content.slice(0, 4000)
  }))

  messages.value.push({ role: 'user', content: text })
  question.value = ''
  loading.value = true
  saveMessages()
  scrollToBottom()

  try {
    const data = await sendChatMessage({ question: text, history })
    messages.value.push({ role: 'assistant', content: data.answer })
  } catch {
    // 错误提示由 request 拦截器统一弹出；这里补一条助手消息便于用户了解情况
    messages.value.push({
      role: 'assistant',
      content: '抱歉，刚才没有回答成功，请稍后重试。'
    })
  } finally {
    loading.value = false
    saveMessages()
    scrollToBottom()
  }
}

const handleClear = async () => {
  try {
    await ElMessageBox.confirm('确定要清空当前对话吗？', '提示', {
      confirmButtonText: '清空',
      cancelButtonText: '取消',
      type: 'warning'
    })
  } catch {
    return
  }
  messages.value = []
  sessionStorage.removeItem(getStorageKey())
  ElMessage.success('对话已清空')
}
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 64px - 48px);
}

.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
}

.chat-card :deep(.el-card__header) {
  padding: 14px 20px;
}

.chat-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chat-header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chat-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

/* 消息区域 */
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
  background: #f9fafc;
}

.chat-empty {
  margin: auto;
  text-align: center;
  max-width: 480px;
}

.empty-title {
  margin: 16px 0 8px;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.empty-desc {
  margin: 0 0 20px;
  font-size: 14px;
  color: #909399;
}

.suggestion-list {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}

.suggestion-item {
  padding: 8px 16px;
  border-radius: 18px;
  background: #fff;
  border: 1px solid #e4e7ed;
  color: #667eea;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.suggestion-item:hover {
  border-color: #667eea;
  background: #f0f2ff;
}

/* 消息气泡 */
.message-row {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.message-row.user {
  flex-direction: row-reverse;
}

.avatar-user {
  background: #667eea;
  flex-shrink: 0;
}

.avatar-assistant {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  flex-shrink: 0;
}

.message-bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.7;
  word-break: break-word;
}

.message-row.user .message-bubble {
  background: #667eea;
  color: #fff;
  border-top-right-radius: 4px;
}

.message-row.assistant .message-bubble {
  background: #fff;
  color: #333;
  border: 1px solid #ebeef5;
  border-top-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.message-content {
  white-space: pre-wrap;
}

/* 思考中动画 */
.typing {
  display: flex;
  align-items: center;
  gap: 5px;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #667eea;
  animation: bounce 1.2s infinite ease-in-out;
}

.dot:nth-child(2) {
  animation-delay: 0.15s;
}

.dot:nth-child(3) {
  animation-delay: 0.3s;
}

.typing-text {
  margin-left: 6px;
  font-size: 13px;
  color: #909399;
}

@keyframes bounce {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.5;
  }
  30% {
    transform: translateY(-5px);
    opacity: 1;
  }
}

/* 输入区域 */
.input-area {
  display: flex;
  gap: 12px;
  align-items: flex-end;
  padding: 16px 20px;
  border-top: 1px solid #ebeef5;
  background: #fff;
}

.input-area :deep(.el-textarea) {
  flex: 1;
}

.send-btn {
  height: 54px;
  padding: 0 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.send-btn:hover:not(:disabled) {
  opacity: 0.9;
}

.send-btn:disabled {
  opacity: 0.5;
}
</style>