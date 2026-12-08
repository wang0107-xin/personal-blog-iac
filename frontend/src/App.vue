<template>
  <el-container class="app">
    <el-header class="header">
      <div class="logo" @click="$router.push('/articles')">📝 我的博客</div>
      <div class="nav">
        <el-button text @click="$router.push('/articles')">首页</el-button>
        <el-button v-if="userStore.isLogin" text @click="$router.push('/write')">写文章</el-button>
        <el-button v-if="userStore.isLogin" text @click="$router.push('/manage')">管理</el-button>
        <template v-if="!userStore.isLogin">
          <el-button text @click="$router.push('/login')">登录</el-button>
          <el-button text type="primary" @click="$router.push('/register')">注册</el-button>
        </template>
        <template v-else>
          <span class="nickname">{{ userStore.user?.nickname || userStore.user?.username }}</span>
          <el-button text @click="handleLogout">退出</el-button>
        </template>
      </div>
    </el-header>
    <el-main class="main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from './store'
import request from './api'

const userStore = useUserStore()
const router = useRouter()

async function handleLogout() {
  try {
    await request.post('/auth/logout')
  } catch (e) {
    /* 后端 token 失效也继续本地退出 */
  }
  userStore.logout()
  ElMessage.success('已退出')
  router.push('/login')
}
</script>

<style>
body {
  margin: 0;
  background: #f5f5f5;
}
.app {
  min-height: 100vh;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #eee;
}
.logo {
  font-size: 20px;
  font-weight: bold;
  cursor: pointer;
}
.nav {
  display: flex;
  align-items: center;
  gap: 4px;
}
.nickname {
  margin-right: 8px;
  color: #666;
}
.main {
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
}
</style>
