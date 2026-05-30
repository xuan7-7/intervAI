<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const quotes = [
  '每一次面试，都是一次成长的机会。',
  '准备是最好的信心来源。',
  '不是看到希望才坚持，而是坚持才看到希望。',
  '机会总是留给有准备的人。',
  '你的价值，远比你想象的更高。',
  '面试不是考试，而是一次双向选择的对话。',
  '失败是成功之路上的加油站。',
  '每一次尝试，都让你离梦想更近一步。',
  '伟大的工作来自于对自己能力的不懈打磨。',
  '今天种下的努力，终会开出花来。',
]

const quote = ref('')

function getRandomQuote() {
  quote.value = quotes[Math.floor(Math.random() * quotes.length)]
}

let timer = null

onMounted(() => {
  getRandomQuote()
  timer = setInterval(getRandomQuote, 3000)
})

onUnmounted(() => {
  clearInterval(timer)
})

function startInterview() {
  router.push('/mock-interview')
}
</script>

<template>
  <div class="home-container">
    <div class="hero-section">
      <!-- 动态问候语 -->
      <p class="greeting" @click="getRandomQuote">
        "{{ quote }}"
      </p>

      <!-- 核心理念 -->
      <h1 class="slogan">让普通人也有路可走</h1>
      <p class="subtitle">AI 驱动的智能面试练习平台，助你从容应对每一次面试</p>

      <!-- 行动按钮 -->
      <el-button
        type="primary"
        size="large"
        round
        class="start-btn"
        @click="startInterview"
      >
        开始模拟面试
      </el-button>
    </div>
  </div>
</template>

<style scoped>
.home-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 60px - 64px);
}

.hero-section {
  text-align: center;
  max-width: 640px;
}

.greeting {
  font-size: 16px;
  color: #888;
  margin-bottom: 32px;
  cursor: pointer;
  user-select: none;
  transition: color 0.3s;
}

.greeting:hover {
  color: #555;
}

.refresh-hint {
  font-size: 12px;
  color: #bbb;
  margin-left: 4px;
}

.slogan {
  font-size: 40px;
  font-weight: 700;
  color: #222;
  margin-bottom: 16px;
  letter-spacing: 2px;
}

.subtitle {
  font-size: 18px;
  color: #666;
  margin-bottom: 48px;
}

.start-btn {
  font-size: 18px;
  padding: 16px 48px;
  height: auto;
  border-radius: 50px;
}
</style>
