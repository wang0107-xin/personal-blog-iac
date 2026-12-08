<template>
  <div class="page">
    <el-tabs v-model="tab">
      <el-tab-pane label="文章管理" name="articles">
        <el-table :data="list">
          <el-table-column prop="title" label="标题" />
          <el-table-column prop="category_name" label="分类" width="120" />
          <el-table-column prop="create_time" label="创建时间" width="180" />
          <el-table-column label="操作" width="180">
            <template #default="{ row }">
              <el-button size="small" @click="$router.push(`/write?id=${row.id}`)">编辑</el-button>
              <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="分类管理" name="categories">
        <div class="category-add">
          <el-input v-model="newCategory" placeholder="新分类名" class="category-input" />
          <el-button type="primary" @click="handleAddCategory">添加分类</el-button>
        </div>
        <div class="category-list">
          <el-tag v-for="c in categories" :key="c.id" class="category-tag">{{ c.name }}</el-tag>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../api'

const tab = ref('articles')
const list = ref([])
const categories = ref([])
const newCategory = ref('')

async function fetchList() {
  const data = await request.get('/articles', { params: { per_page: 100 } })
  list.value = data.list
}

async function fetchCategories() {
  const data = await request.get('/articles/categories')
  categories.value = data.list
}

async function handleDelete(id) {
  await ElMessageBox.confirm('确定删除这篇文章吗？', '提示', { type: 'warning' })
  await request.delete(`/articles/${id}`)
  ElMessage.success('删除成功')
  fetchList()
}

async function handleAddCategory() {
  if (!newCategory.value.trim()) {
    return ElMessage.warning('请输入分类名')
  }
  await request.post('/articles/categories', { name: newCategory.value.trim() })
  ElMessage.success('添加成功')
  newCategory.value = ''
  fetchCategories()
}

onMounted(() => {
  fetchList()
  fetchCategories()
})
</script>

<style scoped>
.category-add {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}
.category-input {
  width: 240px;
}
.category-tag {
  margin: 0 8px 8px 0;
}
</style>
