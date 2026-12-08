<template>
  <div class="page">
    <el-card v-if="article">
      <h1 class="title">{{ article.title }}</h1>
      <div class="meta">
        {{c || '未分类' }} · {{ article.author || '匿名' }} ·
        {{ article.create_time }} · {{ article.views }} 阅读
      </div>
      <el-divider />
      <div class="content">{{ article.content }}</div>
    </el-card>
    <el-empty v-else description="文章不存在" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '../api'

const route = useRoute()
const article = ref(null)

onMounted(async () => {
  try {
    article.value = await request.get(`/articles/${route.params.id}`)
  } catch (e) {
    article.value = null
  }
})
</script>

<style scoped>
.title {
  margin-top: 0;
}
.meta {
  font-size: 13px;
  color: #999;
}
.content {
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 15px;
}
</style>
/*JS 是**单线程**！同一时间只能干一件事。
如果网络请求是同步：浏览器直接卡死，转圈，点按钮、滚动页面全都没反应。
*/