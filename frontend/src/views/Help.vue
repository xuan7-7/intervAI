<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const activeCategory = ref('使用指南')
const email = 'feedback@intervai.com'

const faqGroups = [
  {
    category: '使用指南',
    items: [
      { q: '如何使用模拟面试？', a: '在首页点击"开始模拟面试"，选择目标岗位和技术栈，可选上传简历，AI面试官将开始提问。每轮回答后AI会追问或给出评价。' },
      { q: '支持哪些文件格式？', a: '面试题库支持导入 .md、.txt、.doc、.docx 格式的题目文件。简历上传支持 PDF、Markdown、Word 格式。' },
      { q: 'AI 面试官如何评价？', a: '面试结束时，AI会根据你的回答质量生成综合评价，包括整体表现、优点与不足、改进建议。' },
      { q: '面试可以中途退出吗？', a: '可以，系统会保存已完成的对话记录。但退出后无法继续同一场面试，需要重新开始。' },
    ],
  },
  {
    category: '技术相关',
    items: [
      { q: 'AI 面试题从哪里来？', a: '题目来源于题库管理模块。你可以手动添加题目，也可以批量导入 .md/.txt/.doc/.docx 文件，AI会自动切割分类。' },
      { q: '对话历史会保存多久？', a: '完整的对话历史持久化存储在数据库中。AI 对话上下文缓存在 Redis 中（2小时有效），过期后新一轮对话将重新初始化。' },
      { q: '支持哪些技术栈的面试？', a: '目前支持常见技术岗位：前端开发（Vue/React）、后端开发（Java/Python/Go）、数据分析、产品经理等。技术栈标签可多选。' },
    ],
  },
]

const activeGroup = ref(faqGroups[0])

function switchCategory(cat) {
  activeCategory.value = cat
  activeGroup.value = faqGroups.find(g => g.category === cat)
}

async function copyEmail() {
  try {
    await navigator.clipboard.writeText(email)
    ElMessage.success('邮箱已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败，请手动复制')
  }
}
</script>

<template>
  <div class="help-page">
    <!-- 左侧边栏 -->
    <div class="help-sidebar">
      <div class="sidebar-nav">
        <div
          v-for="g in faqGroups"
          :key="g.category"
          class="sidebar-item"
          :class="{ active: activeCategory === g.category }"
          @click="switchCategory(g.category)"
        >
          {{ g.category }}
        </div>
      </div>

      <!-- 底部反馈 -->
      <div class="sidebar-feedback">
        <p class="feedback-hint">如有问题或建议，欢迎发送邮件反馈</p>
        <p class="email-text" @click="copyEmail">{{ email }}</p>
        <p class="copy-hint">点击复制</p>
      </div>
    </div>

    <!-- 右侧 FAQ 内容 -->
    <div class="help-content">
      <h3 class="faq-title">{{ activeGroup.category }}</h3>
      <el-collapse>
        <el-collapse-item v-for="(item, i) in activeGroup.items" :key="i" :title="item.q">
          <p class="faq-answer">{{ item.a }}</p>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>

<style scoped>
.help-page {
  display: flex;
  gap: 24px;
  min-height: calc(100vh - 60px - 64px);
}

.help-sidebar {
  width: 220px;
  flex-shrink: 0;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
}

.sidebar-nav {
  padding: 16px 0;
}

.sidebar-item {
  display: block;
  padding: 12px 24px;
  font-size: 15px;
  color: #555;
  border-left: 3px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
}

.sidebar-item:hover {
  color: #409eff;
  background: #f5f7fa;
}

.sidebar-item.active {
  color: #409eff;
  border-left-color: #409eff;
  background: #ecf5ff;
  font-weight: 600;
}

/* 底部反馈 */
.sidebar-feedback {
  margin-top: auto;
  padding: 16px;
  border-top: 1px solid #eee;
}

.feedback-hint {
  font-size: 12px;
  color: #999;
  line-height: 1.6;
  margin-bottom: 8px;
}

.email-text {
  font-size: 12px;
  color: #409eff;
  cursor: pointer;
  margin-bottom: 4px;
}

.copy-hint {
  font-size: 11px;
  color: #bbb;
}

/* 右侧内容 */
.help-content {
  flex: 1;
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.faq-title {
  font-size: 20px;
  margin-bottom: 20px;
  color: #222;
}

.faq-answer {
  color: #555;
  line-height: 1.8;
  padding: 4px 0;
}
</style>
