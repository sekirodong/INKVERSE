<template>
  <div class="bazi-content-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>八字解读管理</span>
          <el-button type="primary" @click="handleCreate">新增解读</el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="元素类型">
          <el-select v-model="searchForm.element_type" placeholder="选择元素类型" clearable>
            <el-option label="天干" value="tiangan" />
            <el-option label="地支" value="dizhi" />
            <el-option label="五行" value="wuxing" />
            <el-option label="十神" value="shishen" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadContent">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="contentList" border stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="element_type" label="元素类型" width="120">
          <template #default="{ row }">
            <el-tag>{{ getElementTypeLabel(row.element_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="element_value" label="元素值" width="120" />
        <el-table-column prop="interpretation" label="解读内容" min-width="300" show-overflow-tooltip />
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
        @size-change="loadContent"
        @current-change="loadContent"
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
        <el-form-item label="元素类型" prop="element_type">
          <el-select v-model="form.element_type" placeholder="选择元素类型">
            <el-option label="天干" value="tiangan" />
            <el-option label="地支" value="dizhi" />
            <el-option label="五行" value="wuxing" />
            <el-option label="十神" value="shishen" />
          </el-select>
        </el-form-item>
        <el-form-item label="元素值" prop="element_value">
          <el-input v-model="form.element_value" placeholder="如：甲、子、金、比肩等" />
        </el-form-item>
        <el-form-item label="解读内容" prop="interpretation">
          <el-input v-model="form.interpretation" type="textarea" :rows="6" />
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

interface BaziContent {
  id?: number
  element_type: string
  element_value: string
  interpretation: string
}

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增解读')
const formRef = ref<FormInstance>()

const contentList = ref<BaziContent[]>([])
const searchForm = reactive({
  element_type: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const form = reactive<BaziContent>({
  element_type: '',
  element_value: '',
  interpretation: ''
})

const rules: FormRules = {
  element_type: [{ required: true, message: '请选择元素类型', trigger: 'change' }],
  element_value: [{ required: true, message: '请输入元素值', trigger: 'blur' }],
  interpretation: [{ required: true, message: '请输入解读内容', trigger: 'blur' }]
}

const getElementTypeLabel = (type: string) => {
  const labels: Record<string, string> = {
    tiangan: '天干',
    dizhi: '地支',
    wuxing: '五行',
    shishen: '十神'
  }
  return labels[type] || type
}

const loadContent = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...searchForm
    }
    const response = await adminApi.get('/divination/bazi/content', { params })
    contentList.value = response.items || []
    pagination.total = response.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.element_type = ''
  pagination.page = 1
  loadContent()
}

const handleCreate = () => {
  dialogTitle.value = '新增解读'
  dialogVisible.value = true
}

const handleEdit = (row: BaziContent) => {
  dialogTitle.value = '编辑解读'
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleDelete = async (row: BaziContent) => {
  try {
    await ElMessageBox.confirm('确定要删除这条解读吗？', '提示', {
      type: 'warning'
    })
    await adminApi.delete(`/divination/bazi/content/${row.id}`)
    ElMessage.success('删除成功')
    loadContent()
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
        await adminApi.put(`/divination/bazi/content/${form.id}`, form)
        ElMessage.success('更新成功')
      } else {
        await adminApi.post('/divination/bazi/content', form)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      loadContent()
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
    element_type: '',
    element_value: '',
    interpretation: ''
  })
  delete form.id
}

onMounted(() => {
  loadContent()
})
</script>

<style scoped>
.bazi-content-container {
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
