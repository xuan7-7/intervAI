import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { interviewApi } from '@/api'

export const useInterviewStore = defineStore('interview', () => {
  // ─── 状态 ─────────────────
  const interviewId = ref(null)
  const position = ref('')
  const techStack = ref([])
  const status = ref('idle') // idle | creating | active | ended
  const messages = ref([])
  const evaluation = ref('')
  const isStreaming = ref(false)

  const isActive = computed(() => status.value === 'active')
  const isEnded = computed(() => status.value === 'ended')

  // ─── 创建面试 ──────────────
  async function createInterview(data) {
    status.value = 'creating'
    const fd = new FormData()
    fd.append('position', data.position)
    fd.append('tech_stack', data.tech_stack || '')
    if (data.resume_file) {
      fd.append('resume_file', data.resume_file)
    }
    const res = await interviewApi.create(fd)
    interviewId.value = res.data.id
    position.value = data.position
    techStack.value = data.tech_stack || ''
    messages.value = [
      { role: 'interviewer', content: res.data.first_question || '你好！欢迎参加本次模拟面试，请先简单介绍一下自己吧。' },
    ]
    status.value = 'active'
  }

  // ─── 发送消息（SSE 流式）────
  async function sendMessage(content) {
    messages.value.push({ role: 'candidate', content })
    isStreaming.value = true

    // 占位 AI 回复
    const aiMsg = { role: 'interviewer', content: '' }
    messages.value.push(aiMsg)

    try {
      const response = await fetch(`/api/interviews/${interviewId.value}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: content }),
      })

      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const text = decoder.decode(value, { stream: true })
        // 解析 SSE 数据
        const lines = text.split('\n')
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const chunk = line.slice(6)
            if (chunk === '[DONE]') continue
            aiMsg.content += chunk
          }
        }
      }
    } catch {
      // 后端未就绪时的模拟回复
      aiMsg.content = '（后端服务未启动，这里将是 AI 面试官的实时回复）'
    } finally {
      isStreaming.value = false
    }
  }

  // ─── 结束面试 ──────────────
  async function endInterview() {
    try {
      const res = await interviewApi.end(interviewId.value)
      evaluation.value = res.data.evaluation || '面试已结束。'
    } catch {
      evaluation.value = '面试已结束，AI 评价将在后端就绪后展示。'
    }
    status.value = 'ended'
  }

  // ─── 重置 ─────────────────
  function reset() {
    interviewId.value = null
    position.value = ''
    techStack.value = []
    status.value = 'idle'
    messages.value = []
    evaluation.value = ''
    isStreaming.value = false
  }

  return {
    interviewId, position, techStack, status, messages, evaluation, isStreaming,
    isActive, isEnded,
    createInterview, sendMessage, endInterview, reset,
  }
})
