import axios from 'axios'
import { ElMessage } from 'element-plus'

// axios 实例，baseURL 指向 /api（由 vite proxy 转发到后端）
const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 请求拦截器：自动带上 token
request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器：统一处理后端 { code, msg, data } 格式
request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code === 200) {
      return res.data // 直接返回 data 部分
    }
    if (res.code === 401) {
      // 未登录/失效，清掉本地登录态
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
    ElMessage.error(res.msg || '请求失败')
    return Promise.reject(new Error(res.msg))
  },
  (error) => {
    ElMessage.error(error.message || '网络错误')
    return Promise.reject(error)
  }
)

export default request
