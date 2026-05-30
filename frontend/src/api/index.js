import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// 响应拦截：统一错误提示
request.interceptors.response.use(
  (response) => response,
  (error) => {
    const msg = error.response?.data?.detail || error.message || '请求失败'
    ElMessage.error(msg)
    return Promise.reject(error)
  }
)

export default request

// ─── 题库 API ──────────────────────
export const questionApi = {
  list: (params) => request.get('/questions', { params }),
  create: (data) => request.post('/questions', data),
  update: (id, data) => request.put(`/questions/${id}`, data),
  remove: (id) => request.delete(`/questions/${id}`),
  import: (file) => {
    const form = new FormData()
    form.append('file', file)
    return request.post('/questions/import', form)
  },
  importConfirm: (data) => request.post('/questions/import/confirm', data),
}

// ─── 面试 API ──────────────────────
export const interviewApi = {
  create: (formData) => request.post('/interviews', formData),
  // 流式对话不走 axios，用原生 fetch
  end: (id) => request.post(`/interviews/${id}/end`),
  messages: (id) => request.get(`/interviews/${id}/messages`),
}

// ─── 报告 API ──────────────────────
export const reportApi = {
  stats: () => request.get('/reports/stats'),
  recent: () => request.get('/reports/recent'),
}
