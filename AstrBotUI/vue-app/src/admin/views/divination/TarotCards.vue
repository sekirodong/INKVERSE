<template>
  <div class="tarot-cards-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>塔罗牌管理</span>
          <el-button type="primary" @click="handleCreate">新增塔罗牌</el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="牌名">
          <el-input v-model="searchForm.name" placeholder="输入牌名搜索" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadCards">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="cards" border stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="牌名" width="150" />
        <el-table-column prop="upright_meaning" label="正位含义" min-width="200" show-overflow-tooltip />
        <el-table-column prop="reversed_meaning" label="逆位含义" min-width="200" show-overflow-tooltip />
        <el-table-column prop="keywords" label="关键词" width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadCards"
        @current-change="loadCards"
        class="pagination"
      />
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="700px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="牌名" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="正位含义" prop="upright_meaning">
          <el-input v-model="form.upright_meaning" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="逆位含义" prop="reversed_meaning">
          <el-input v-model="form.reversed_meaning" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="关键词" prop="keywords">
          <el-input v-model="form.keywords" placeholder="用逗号分隔多个关键词" />
        </el-form-item>
        <el-form-item label="图片URL" prop="image_url">
          <el-input v-model="form.image_url" placeholder="塔罗牌图片URL" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { adminApi } from '../../api/admin'

interface TarotCard {
  id?: number
  name: string
  upright_meaning: string
  reversed_meaning: string
  keywords: string
  image_url?: string
}

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增塔罗牌')
const formRef = ref<FormInstance>()

const cards = ref<TarotCard[]>([])
const searchForm = reactive({
  name: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const form = reactive<TarotCard>({
  name: '',
  upright_meaning: '',
  reversed_meaning: '',
  keywords: '',
  image_url: ''
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入牌名', trigger: 'blur' }],
  upright_meaning: [{ required: true, message: '请输入正位含义', trigger: 'blur' }],
  reversed_meaning: [{ required: true, message: '请输入逆位含义', trigger: 'blur' }]
}

const loadCards = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...searchForm
    }
    const response = await adminApi.get('/divination/tarot/cards', { params })
    cards.value = response.items || []
    pagination.total = response.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.name = ''
  pagination.page = 1
  loadCards()
}

const handleCreate = () => {
  dialogTitle.value = '新增塔罗牌'
  dialogVisible.value = true
}

const handleEdit = (row: TarotCard) => {
  dialogTitle.value = '编辑塔罗牌'
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleDelete = async (row: TarotCard) => {
  try {
    await ElMessageBox.confirm('确定要删除这张塔罗牌吗？', '提示', {
      type: 'warning'
    })
    await adminApi.delete(`/divination/tarot/cards/${row.id}`)
    ElMessage.success('删除成功')
    loadCards()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      if (form.id) {
        await adminApi.put(`/divination/tarot/cards/${form.id}`, form)
        ElMessage.success('更新成功')
      } else {
        await adminApi.post('/divination/tarot/cards', form)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      loadCards()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(form, {
    name: '',
    upright_meaning: '',
    reversed_meaning: '',
    keywords: '',
    image_url: ''
  })
  delete form.id
}

onMounted(() => {
  loadCards()
})
</script>

<style scoped>
.tarot-cards-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
