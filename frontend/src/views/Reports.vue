<script setup>
import { ref, onMounted } from 'vue'
import { reportApi } from '@/api'

const stats = ref({ total_interviews: 0, total_duration: 0 })
const recentList = ref([])

function formatDuration(seconds) {
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return m > 0 ? `${m}分${s}秒` : `${s}秒`
}

onMounted(async () => {
  try {
    const [statsRes, recentRes] = await Promise.all([
      reportApi.stats(),
      reportApi.recent(),
    ])
    stats.value = statsRes.data
    recentList.value = recentRes.data || []
  } catch {
    // 后端未就绪时展示占位数据
    stats.value = { total_interviews: 0, total_duration: 0 }
    recentList.value = []
  }
})
</script>

<template>
  <div class="reports-page">
    <!-- 统计卡片 -->
    <div class="stats-row">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-value">{{ stats.total_interviews }}</div>
        <div class="stat-label">累计面试次数</div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-value">{{ formatDuration(stats.total_duration) }}</div>
        <div class="stat-label">总练习时长</div>
      </el-card>
    </div>

    <!-- 最近面试时间线 -->
    <el-card class="timeline-card">
      <template #header>
        <span class="card-title">最近面试记录</span>
      </template>

      <el-timeline v-if="recentList.length">
        <el-timeline-item
          v-for="item in recentList"
          :key="item.id"
          :timestamp="item.created_at"
          placement="top"
        >
          <div class="timeline-item">
            <strong>{{ item.position }}</strong>
            <span class="timeline-duration">· {{ formatDuration(item.duration || 0) }}</span>
            <p class="timeline-eval">
              {{ (item.evaluation || '').slice(0, 50) }}{{ (item.evaluation || '').length > 50 ? '...' : '' }}
            </p>
          </div>
        </el-timeline-item>
      </el-timeline>

      <el-empty v-else description="暂无面试记录" />
    </el-card>
  </div>
</template>

<style scoped>
.reports-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.stats-row {
  display: flex;
  gap: 24px;
}

.stat-card {
  flex: 1;
  text-align: center;
  padding: 8px;
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  color: #409eff;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #888;
}

.card-title {
  font-weight: 600;
  font-size: 16px;
}

.timeline-item strong {
  font-size: 15px;
  color: #333;
}

.timeline-duration {
  color: #999;
  font-size: 13px;
  margin-left: 8px;
}

.timeline-eval {
  margin-top: 4px;
  color: #666;
  font-size: 14px;
}
</style>
