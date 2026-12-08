<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 class="title">登录</h2>
      <el-form @submit.prevent="handleLogin">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" show-password />
        </el-form-item>
        <el-form-item>
          <div class="captcha-row">
            <el-input v-model="form.captcha_code" placeholder="验证码" />
            <img :src="captchaImg" class="captcha-img" title="点击刷新" @click="refreshCaptcha" />
          </div>
        </el-form-item>
        <el-button type="primary" class="submit" native-type="submit" :loading="loading">登录</el-button>
      </el-form>
      <div class="switch">
        没有账号？
        <el-link type="primary" @click="$router.push('/register')">去注册</el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../api'
import { useUserStore } from '../store'

const router = useRouter()
const userStore = useUserStore()

const form = ref({ username: '', password: '', captcha_code: '' })
const captchaId = ref('')
const captchaImg = ref('')
const loading = ref(false)

// 刷新验证码：重新生成一个 cur_id 并拉取新图片
function refreshCaptcha() {
  captchaId.value = 'cap_' + Date.now()
  captchaImg.value = `/api/auth/captcha?cur_id=${captchaId.value}&t=${Date.now()}`
}

async function handleLogin() {
  if (!form.value.username || !form.value.password || !form.value.captcha_code) {
    return ElMessage.warning('请填写完整信息')
  }
  loading.value = true
  try {
    const data = await request.post('/auth/login', {
      username: form.value.username,
      password: form.value.password,
      captcha_id: captchaId.value,
      captcha_code: form.value.captcha_code,
    })
    userStore.setLogin(data.token, data.user)
    ElMessage.success('登录成功')
    router.push('/articles')
  } catch (e) {
    refreshCaptcha() // 登录失败刷新验证码
  } finally {
    loading.value = false
  }
}

onMounted(refreshCaptcha)
</script>

<style scoped>
.auth-page {
  display: flex;
  justify-content: center;
  padding-top: 60px;
}
.auth-card {
  width: 400px;
}
.title {
  text-align: center;
}
.captcha-row {
  display: flex;
  gap: 8px;
  width: 100%;
}
.captcha-img {
  height: 32px;
  width: 100px;
  cursor: pointer;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
}
.submit {
  width: 100%;
}
.switch {
  margin-top: 12px;
  text-align: center;
  font-size: 14px;
  color: #666;
}
</style>
