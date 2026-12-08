import { defineStore } from 'pinia'

// 用户状态：登录态存在 localStorage，刷新页面不丢
export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null'),
  }),
  getters: {
    isLogin: (state) => !!state.token,
  },
  actions: {
    setLogin(token, user) {
      this.token = token
      this.user = user
      localStorage.setItem('token', token)
      localStorage.setItem('user', JSON.stringify(user))
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  },
})
/*
整体跑一遍完整流程（帮你串起来）
用户登录成功 → 登录组件调用 userStore.setLogin(token, user)
setLogin：
更新 Pinia 仓库内存中的 token、user
同时把数据存到浏览器 localStorage
任意页面想判断是否登录：读取 userStore.isLogin
用户刷新浏览器页面：
仓库 state 自动执行，从 localStorage 读取 token、user
登录状态不会消失
用户点退出登录 → 调用 userStore.logout()
清空 Pinia 内存
删除 localStorage 里面的登录信息
极简总结
state：仓库存什么数据；初始化从 localStorage 拿数据
getters：根据现有数据，算出一个新状态（是否登录）
actions：仓库里面的函数，用来修改仓库数据，同时读写 localStorage
Pinia 负责全局响应式共享数据；localStorage 负责持久化，刷新页面不丢
*/