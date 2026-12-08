<template>
  <div class="page">
    <div class="toolbar">
      <el-input
        v-model="keyword"
        placeholder="搜索标题"
        clearable
        class="search"
        @keyup.enter="fetchList"
      />
      <el-select v-model="categoryId" placeholder="全部分类" clearable class="category" @change="fetchList">
        <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-button type="primary" @click="fetchList">搜索</el-button>
    </div>

    <el-card
      v-for="a in list"
      :key="a.id"
      class="article-card"
      shadow="hover"
      @click="$router.push(`/articles/${a.id}`)"
    >
      <div class="article-title">{{ a.title }}</div>
      <div class="article-meta">
        {{ a.category_name || '未分类' }} · {{ a.author || '匿名' }} ·
        {{ a.create_time }} · {{ a.views }} 阅读
      </div>
      <div class="article-summary">{{ a.summary || '暂无摘要' }}</div>
    </el-card>

    <el-empty v-if="!list.length" description="暂无文章" />

    <el-pagination
      v-if="total > perPage"
      v-model:current-page="page"
      background
      layout="prev, pager, next"
      :total="total"
      :page-size="perPage"
      class="pagination"
      @current-change="fetchList"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../api'

const list = ref([])
const categories = ref([])
const keyword = ref('')
const categoryId = ref(null)
const page = ref(1)
const perPage = ref(10)
const total = ref(0)

async function fetchList() {
  const params = { page: page.value, per_page: perPage.value }
  if (keyword.value) params.keyword = keyword.value
  if (categoryId.value) params.category_id = categoryId.value
  const data = await request.get('/articles', { params })
  list.value = data.list
  total.value = data.total
}

async function fetchCategories() {
  const data = await request.get('/articles/categories')
  categories.value = data.list
}

onMounted(() => {
  fetchList()
  fetchCategories()
})
</script>

<style scoped>
.toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}
.search {
  width: 240px;
}
.category {
  width: 160px;
}
.article-card {
  margin-bottom: 12px;
  cursor: pointer;
}
.article-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 6px;
}
.article-meta {
  font-size: 13px;
  color: #999;
  margin-bottom: 6px;
}
.article-summary {
  font-size: 14px;
  color: #666;
}
.pagination {
  margin-top: 16px;
  justify-content: center;
}
</style>
