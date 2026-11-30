<template>
  <div class="mbti-questions-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>MBTI题库管理</span>
          <el-button type="primary" @click="handleCreate">新增题目</el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="维度">
          <el-select v-model="searchForm.dimension" placeholder="选择维度" clearable>
            <el-option label="E/I (外向/内向)" value="EI" />
            <el-option label="S/N (感觉/直觉)" value="SN" />
            <el-option label="T/F (思考/情感)" value="TF" />
            <el-option label="J/P (判断/知觉)" value="JP" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadQuestions">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="questions" border stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="question_text" label="题目" min-width="200" />
        <el-table-column prop="option_a" label="选项A" width="150" />
        <el-table-column prop="option_b" label="选项B" width="150" />
        <el-table-column prop="dimension" label="维度" width="100">
          <template #default="{ row }">
            <el-tag>{{ row.dimension }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="direction" label="方向" width="100" />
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
        @size-change="loadQuestions"
        @current-change="loadQuestions"
        class="pagination"
      />
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="题目" prop="question_text">
          <el-input v-model="form.question_text" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="选项A" prop="option_a">
          <el-input v-model="form.option_a" />
        </el-form-item>
        <el-form-item label="选项B" prop="option_b">
          <el-input v-model="form.option_b" />
        </el-form-item>
        <el-form-item label="维度" prop="dimension">
          <el-select v-model="form.dimension" placeholder="选择维度">
            <el-option label="E/I (外向/内向)" value="EI" />
            <el-option label="S/N (感觉/直觉)" value="SN" />
            <el-option label="T/F (思考/情感)" value="TF" />
            <el-option label="J/P (判断/知觉)" value="JP" />
          </el-select>
        </el-form-item>
        <el-form-item label="方向" prop="direction">
          <el-select v-model="form.direction" placeholder="选择方向">
            <el-option label="A" value="A" />
            <el-option label="B" value="B" />
          </el-select>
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

interface MBTIQuestion {
  id?: number
  question_text: string
  option_a: string
  option_b: string
  dimension: string
  direction: string
}

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增题目')
const formRef = ref<FormInstance>()

const questions = ref<MBTIQuestion[]>([])
const searchForm = reactive({
  dimension: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const form = reactive<MBTIQuestion>({
  question_text: '',
  option_a: '',
  option_b: '',
  dimension: '',
  direction: ''
})

const rules: FormRules = {
  question_text: [{ required: true, message: '请输入题目', trigger: 'blur' }],
  option_a: [{ required: true, message: '请输入选项A', trigger: 'blur' }],
  option_b: [{ required: true, message: '请输入选项B', trigger: 'blur' }],
  dimension: [{ required: true, message: '请选择维度', trigger: 'change' }],
  direction: [{ required: true, message: '请选择方向', trigger: 'change' }]
}

const loadQuestions = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...searchForm
    }
    const response = await adminApi.get('/divination/mbti/questions', { params })
    // 响应拦截器返回 response.data.data,所以直接访问 response.items
    questions.value = response.items || []
    pagination.total = response.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.dimension = ''
  pagination.page = 1
  loadQuestions()
}

const handleCreate = () => {
  dialogTitle.value = '新增题目'
  dialogVisible.value = true
}

const handleEdit = (row: MBTIQuestion) => {
  dialogTitle.value = '编辑题目'
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleDelete = async (row: MBTIQuestion) => {
  try {
    await ElMessageBox.confirm('确定要删除这个题目吗？', '提示', {
      type: 'warning'
    })
    await adminApi.delete(`/divination/mbti/questions/${row.id}`)
    ElMessage.success('删除成功')
    loadQuestions()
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
        await adminApi.put(`/divination/mbti/questions/${form.id}`, form)
        ElMessage.success('更新成功')
      } else {
        await adminApi.post('/divination/mbti/questions', form)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      loadQuestions()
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
    question_text: '',
    option_a: '',
    option_b: '',
    dimension: '',
    direction: ''
  })
  delete form.id
}

onMounted(() => {
  loadQuestions()
})
</script>

<style scoped>
.mbti-questions-container {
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
