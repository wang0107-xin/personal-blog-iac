<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 class="title">注册</h2>
      <el-form @submit.prevent="handleRegister">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名（3-20 位字母数字下划线）" />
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
        <el-button type="primary" class="submit" native-type="submit" :loading="loading">注册</el-button>
      </el-form>
      <div class="switch">
        已有账号？
        <el-link type="primary" @click="$router.push('/login')">去登录</el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../api'

const router = useRouter()

const form = ref({ username: '', password: '', captcha_code: '' })
const captchaId = ref('')
const captchaImg = ref('')
const loading = ref(false)

function refreshCaptcha() {
  captchaId.value = 'cap_' + Date.now()
  captchaImg.value = `/api/auth/captcha?cur_id=${captchaId.value}&t=${Date.now()}`
}

async function handleRegister() {
  if (!form.value.username || !form.value.password || !form.value.captcha_code) {
    return ElMessage.warning('请填写完整信息')
  }
  loading.value = true
  try {
    await request.post('/auth/register', {
      username: form.value.username,
      password: form.value.password,
      captcha_id: captchaId.value,
      captcha_code: form.value.captcha_code,
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    refreshCaptcha()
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
