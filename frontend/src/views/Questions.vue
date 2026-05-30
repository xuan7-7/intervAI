<script setup>
import { ref, reactive, onMounted } from 'vue'
import { questionApi } from '@/api'

// ─── 数据状态 ─────────────────
const tableData = ref([])
const total = ref(0)
const loading = ref(false)
const selectedRows = ref([])

const filters = reactive({
  keyword: '',
  industry: '',
  page: 1,
  pageSize: 20,
})

const industryOptions = ['计算机', '法律', '金融', '医疗', '教育', '建筑', '传媒', '其他']
const difficultyMap = { 1: '简单', 2: '中等', 3: '困难' }

// ─── 加载数据 ─────────────────
async function fetchData() {
  loading.value = true
  try {
    const res = await questionApi.list(filters)
    tableData.value = res.data.items || []
    total.value = res.data.total || 0
  } catch {
    // 后端未就绪，不做错误提示
    tableData.value = []
  } finally {
    loading.value = false
  }
}

function onSearch() {
  filters.page = 1
  fetchData()
}

function onPageChange(page) {
  filters.page = page
  fetchData()
}

onMounted(fetchData)

// ─── 新增/编辑弹窗 ─────────────
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = reactive({ id: null, title: '', answer: '', industry: '', difficulty: 1 })

function openCreate() {
  isEdit.value = false
  Object.assign(form, { id: null, title: '', answer: '', industry: '', difficulty: 1 })
  dialogVisible.value = true
}

function openEdit(row) {
  isEdit.value = true
  Object.assign(form, { ...row })
  dialogVisible.value = true
}

async function handleSave() {
  if (isEdit.value) {
    await questionApi.update(form.id, form)
  } else {
    await questionApi.create(form)
  }
  dialogVisible.value = false
  fetchData()
}

async function handleDelete(row) {
  await questionApi.remove(row.id)
  fetchData()
}

async function batchDelete() {
  const ids = selectedRows.value.map(r => r.id)
  await Promise.all(ids.map(id => questionApi.remove(id)))
  selectedRows.value = []
  fetchData()
}

function handleSelectionChange(rows) {
  selectedRows.value = rows
}

// ─── 导入 ──────────────────────
const importing = ref(false)
const importPreview = ref([])
const importDialogVisible = ref(false)

async function handleFileChange(file) {
  if (!file) return
  importing.value = true
  try {
    const res = await questionApi.import(file.raw)
    importPreview.value = res.data.items || []
    importDialogVisible.value = true
  } catch {
    // 后端未就绪
  } finally {
    importing.value = false
  }
}

async function confirmImport() {
  const items = importPreview.value.map(item => ({
    title: item.title,
    answer: item.answer || '',
    industry: item.industry || '其他',
    difficulty: item.difficulty || 1,
  }))
  await questionApi.importConfirm(items)
  importDialogVisible.value = false
  fetchData()
}
</script>

<template>
  <div class="questions-page">
    <!-- 顶部操作栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索题目关键词..."
          clearable
          style="width: 240px"
          @keyup.enter="onSearch"
        />
        <el-select
          v-model="filters.industry"
          placeholder="行业筛选"
          clearable
          style="width: 140px"
          @change="onSearch"
        >
          <el-option
            v-for="item in industryOptions"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
        <el-button type="primary" @click="onSearch">搜索</el-button>
      </div>
      <div class="toolbar-right">
        <el-button
          v-if="selectedRows.length"
          type="danger"
          plain
          @click="batchDelete"
        >
          删除选中（{{ selectedRows.length }}）
        </el-button>
        <el-button @click="openCreate">新增题目</el-button>
        <el-upload
          :auto-upload="false"
          :on-change="handleFileChange"
          :show-file-list="false"
          accept=".md,.txt,.doc,.docx"
        >
          <el-button type="primary" plain :loading="importing">导入文件</el-button>
        </el-upload>
      </div>
    </div>

    <!-- 表格 -->
    <el-table :data="tableData" v-loading="loading" stripe style="width: 100%" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="45" />
      <el-table-column prop="title" label="题目标题" min-width="300" show-overflow-tooltip />
      <el-table-column prop="industry" label="行业" width="100" />
      <el-table-column prop="difficulty" label="难度" width="80">
        <template #default="{ row }">{{ difficultyMap[row.difficulty] || '-' }}</template>
      </el-table-column>
      <el-table-column prop="source" label="来源" width="80">
        <template #default="{ row }">{{ row.source === 'import' ? '导入' : '手动' }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button size="small" text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-popconfirm title="确定删除该题目？" @confirm="handleDelete(row)">
            <template #reference>
              <el-button size="small" text type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="filters.page"
        :page-size="filters.pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="onPageChange"
      />
    </div>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑题目' : '新增题目'"
      width="560px"
    >
      <el-form :model="form" label-width="80px">
        <el-form-item label="题目标题">
          <el-input v-model="form.title" placeholder="请输入题目标题" />
        </el-form-item>
        <el-form-item label="参考答案">
          <el-input v-model="form.answer" type="textarea" :rows="4" placeholder="请输入参考答案" />
        </el-form-item>
        <el-form-item label="行业标签">
          <el-select v-model="form.industry" placeholder="请选择行业" style="width: 100%">
            <el-option v-for="item in industryOptions" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-radio-group v-model="form.difficulty">
            <el-radio :value="1">简单</el-radio>
            <el-radio :value="2">中等</el-radio>
            <el-radio :value="3">困难</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- 导入预览弹窗 -->
    <el-dialog v-model="importDialogVisible" title="导入预览" width="800px">
      <p style="margin-bottom: 12px; color: #888;">
        AI 已识别 {{ importPreview.length }} 道题目，确认后导入题库
      </p>
      <el-table :data="importPreview" max-height="400" stripe>
        <el-table-column prop="title" label="题目标题" min-width="260" show-overflow-tooltip />
        <el-table-column prop="industry" label="行业" width="80" />
        <el-table-column label="难度" width="70">
          <template #default="{ row }">
            <el-tag :type="row.difficulty === 3 ? 'danger' : row.difficulty === 2 ? 'warning' : ''" size="small">
              {{ { 1: '简单', 2: '中等', 3: '困难' }[row.difficulty] || '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="answer" label="参考答案" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">{{ (row.answer || '').slice(0, 60) }}{{ (row.answer || '').length > 60 ? '...' : '' }}</template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmImport">确认导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.questions-page {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
}

.toolbar-left {
  display: flex;
  gap: 12px;
  align-items: center;
}

.toolbar-right {
  display: flex;
  gap: 12px;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>
