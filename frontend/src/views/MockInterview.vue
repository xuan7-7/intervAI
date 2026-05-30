<script setup>
import { ref, reactive, computed } from 'vue'
import { useInterviewStore } from '@/stores/interview'

const store = useInterviewStore()

// ─── 创建面试表单 ────────────
const positionOptions = ['前端开发', '后端开发', '数据分析', '产品经理', 'UI/UX 设计', '测试开发', '运维工程师']
const techOptions = ['Vue', 'React', 'Angular', 'Node.js', 'Java', 'Python', 'Go', 'MySQL', 'Redis', 'Docker', 'K8s', 'AWS']

const form = reactive({
  position: '',
  techStack: [],
  resumeFile: null,
})

const creating = ref(false)

async function startInterview() {
  if (!form.position) return
  creating.value = true
  try {
    const data = {
      position: form.position,
      tech_stack: form.techStack.join(','),
      resume_file: form.resumeFile?.raw || null,
    }
    await store.createInterview(data)
  } catch {
    // 后端未就绪时使用模拟数据
    store.status = 'active'
    store.messages = [
      { role: 'interviewer', content: '你好！欢迎参加本次模拟面试。首先请你简单介绍一下自己吧。' },
    ]
  } finally {
    creating.value = false
  }
}

// ─── 对话 ────────────────────
const inputMessage = ref('')

async function sendMessage() {
  const text = inputMessage.value.trim()
  if (!text || store.isStreaming) return
  inputMessage.value = ''
  await store.sendMessage(text)
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

const ending = ref(false)

async function handleEnd() {
  ending.value = true
  try {
    await store.endInterview()
  } finally {
    ending.value = false
  }
}

function handleRestart() {
  store.reset()
  Object.assign(form, { position: '', techStack: [], resumeFile: null })
}

// ─── 简历上传 ────────────────
function handleFileChange(file) {
  form.resumeFile = file
}
</script>

<template>
  <div class="mock-page">
    <!-- 创建面试表单 -->
    <div v-if="store.status === 'idle' || store.status === 'creating'" class="create-panel">
      <h2 class="panel-title">开始模拟面试</h2>
      <p class="panel-desc">选择目标岗位和技术栈，AI 面试官将为你量身定制面试</p>

      <el-form :model="form" label-width="100px" class="create-form">
        <el-form-item label="目标岗位" required>
          <el-select v-model="form.position" placeholder="请选择目标岗位" style="width: 100%">
            <el-option v-for="p in positionOptions" :key="p" :label="p" :value="p" />
          </el-select>
        </el-form-item>

        <el-form-item label="技术栈">
          <el-select
            v-model="form.techStack"
            multiple
            filterable
            placeholder="请选择技术栈（可多选）"
            style="width: 100%"
          >
            <el-option v-for="t in techOptions" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>

        <el-form-item label="上传简历">
          <el-upload
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            accept=".pdf,.md,.doc,.docx"
            drag
          >
            <el-icon><UploadFilled /></el-icon>
            <div>拖拽或点击上传简历（可选）</div>
            <template #tip>
              <div class="upload-tip">支持 PDF / Markdown / Word，限 10MB</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="creating"
            :disabled="!form.position"
            @click="startInterview"
          >
            开始面试
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 对话界面 -->
    <div v-if="store.isActive" class="chat-panel">
      <div class="chat-header">
        <span>{{ store.position }} 模拟面试</span>
        <el-button type="danger" plain size="small" :loading="ending" @click="handleEnd">结束面试</el-button>
      </div>

      <div class="chat-body" ref="chatBody">
        <div
          v-for="(msg, i) in store.messages"
          :key="i"
          :class="['chat-msg', msg.role === 'candidate' ? 'msg-right' : 'msg-left']"
        >
          <div class="msg-avatar">
            {{ msg.role === 'interviewer' ? '🤖' : '👤' }}
          </div>
          <div class="msg-bubble">{{ msg.content }}</div>
        </div>
        <div v-if="store.isStreaming" class="chat-msg msg-left">
          <div class="msg-avatar">🤖</div>
          <div class="msg-bubble typing">思考中...</div>
        </div>
      </div>

      <div class="chat-input-area">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="2"
          placeholder="输入你的回答..."
          :disabled="store.isStreaming"
          @keydown="handleKeydown"
        />
        <el-button
          type="primary"
          :disabled="!inputMessage.trim() || store.isStreaming"
          @click="sendMessage"
        >
          发送
        </el-button>
      </div>
    </div>

    <!-- 评价结果 -->
    <div v-if="store.isEnded" class="result-panel">
      <h2>面试结束</h2>
      <div class="evaluation-card">
        <h3>AI 综合评价</h3>
        <p>{{ store.evaluation }}</p>
      </div>
      <el-button type="primary" size="large" @click="handleRestart">再来一次</el-button>
    </div>
  </div>
</template>

<style scoped>
.mock-page {
  max-width: 800px;
  margin: 0 auto;
}

/* 创建面板 */
.create-panel {
  background: #fff;
  border-radius: 8px;
  padding: 32px;
}

.panel-title {
  font-size: 24px;
  margin-bottom: 8px;
}

.panel-desc {
  color: #888;
  margin-bottom: 32px;
}

.create-form {
  max-width: 560px;
}

.upload-tip {
  color: #bbb;
  font-size: 12px;
}

/* 对话面板 */
.chat-panel {
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  height: calc(100vh - 60px - 64px);
  min-height: 500px;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid #eee;
  font-weight: 600;
}

.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.chat-msg {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 20px;
  width: 100%;
}

.msg-left {
  justify-content: flex-start;
}

.msg-right {
  flex-direction: row-reverse;
}

.msg-avatar {
  font-size: 28px;
  flex-shrink: 0;
}

.msg-bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 15px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.msg-left .msg-bubble {
  background: #f0f0f0;
  color: #333;
}

.msg-right .msg-bubble {
  background: #409eff;
  color: #fff;
}

.typing {
  color: #999 !important;
  font-style: italic;
}

.chat-input-area {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #eee;
  align-items: flex-end;
}

.chat-input-area .el-textarea {
  flex: 1;
}

/* 结果面板 */
.result-panel {
  text-align: center;
  padding: 48px 32px;
  background: #fff;
  border-radius: 8px;
}

.evaluation-card {
  background: #f9f9f9;
  border-radius: 8px;
  padding: 24px;
  margin: 32px 0;
  text-align: left;
}

.evaluation-card h3 {
  margin-bottom: 12px;
  color: #333;
}

.evaluation-card p {
  color: #555;
  line-height: 1.8;
  white-space: pre-wrap;
}
</style>
