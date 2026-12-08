<template>
  <div class="page">
    <el-card>
      <h2>{{ isEdit ? '编辑文章' : '写文章' }}</h2>
      <el-form label-width="60px">
        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category_id" placeholder="选择分类" clearable>
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="摘要">
          <el-input v-model="form.summary" type="textarea" :rows="2" placeholder="选填" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="form.content" type="textarea" :rows="12" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave">保存</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../api'

const route = useRoute()
const router = useRouter()

const isEdit = ref(false)
const form = ref({ title: '', content: '', summary: '', category_id: null })
const categories = ref([])

async function fetchCategories() {
  const data = await request.get('/articles/categories')
  categories.value = data.list
}

onMounted(async () => {
  fetchCategories()
  // 带 ?id= 表示编辑已有文章
  if (route.query.id) {
    isEdit.value = true
    const a = await request.get(`/articles/${route.query.id}`)
    form.value = {
      title: a.title,
      content: a.content,
      summary: a.summary,
      category_id: a.category_id,
    }
  }
})

async function handleSave() {
  if (!form.value.title || !form.value.content) {
    return ElMessage.warning('标题和内容不能为空')
  }
  if (isEdit.value) {
    await request.put(`/articles/${route.query.id}`, form.value)
  } else {
    await request.post('/articles', form.value)
  }
  ElMessage.success('保存成功')
  router.push('/articles')
}
</script>
