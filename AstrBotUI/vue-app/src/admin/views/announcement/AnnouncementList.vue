<template>
  <div class="announcement-manage-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <span>官方消息管理</span>
          <el-button type="primary" @click="openCreateDialog">
            <el-icon><Plus /></el-icon>发布新通知
          </el-button>
        </div>
      </template>

      <!-- 搜索 & 筛选 -->
      <div class="filter-container">
        <el-button type="default" @click="fetchAnnouncements">
          <el-icon><Refresh /></el-icon>刷新列表
        </el-button>
      </div>

      <!-- 表格 -->
      <el-table
        v-loading="loading"
        :data="announcements"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
        <el-table-column label="状态" width="120" align="center">
          <template #default="scope">
            <el-switch
              v-model="scope.row.is_active"
              @change="handleStatusChange(scope.row)"
              active-text="上架中"
              inactive-text="已下架"
              inline-prompt
            />
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级权重" width="120" align="center" />
        <el-table-column label="发布时间" width="200" align="center">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="center" fixed="right">
          <template #default="scope">
            <el-button 
              type="danger" 
              size="small" 
              circle
              @click="handleDelete(scope.row)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="pagination.total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 发布弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      title="发布全站官方消息"
      width="600px"
      :before-close="handleDialogClose"
    >
      <el-form 
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="消息标题" prop="title">
          <el-input v-model="form.title" placeholder="如：系统升级公告" />
        </el-form-item>
        
        <el-form-item label="正文内容" prop="content">
          <el-input 
            v-model="form.content" 
            type="textarea" 
            :rows="6"
            placeholder="支持文本..." 
          />
        </el-form-item>

        <el-form-item label="优先级" prop="priority">
          <el-input-number v-model="form.priority" :min="0" :max="999" />
          <div class="form-hint">数字越大排在越上面（默认0）</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitForm" :loading="submitting">
            确 认 发 布
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Plus, Delete, Edit, Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { adminApi } from '../../api/admin' // Restore using special Admin API Axios instance

// --- State ---
const loading = ref(false)
const announcements = ref<any[]>([])
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// --- Dialog State ---
const dialogVisible = ref(false)
const submitting = ref(false)
const formRef = ref<FormInstance>()
const form = reactive({
  title: '',
  content: '',
  priority: 0
})

const rules = reactive<FormRules>({
  title: [
    { required: true, message: '请输入消息标题', trigger: 'blur' },
    { min: 2, max: 100, message: '长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入正文内容', trigger: 'blur' }
  ]
})

// --- Methods ---
const formatDate = (dateStr: string) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  })
}

const fetchAnnouncements = async () => {
  loading.value = true
  try {
    const res = await adminApi.announcements.getList({
      page: pagination.page,
      per_page: pagination.page_size
    })
    // res is unwrapped by interceptor: response.data.data
    announcements.value = res.items || []
    pagination.total = res.total || 0
  } catch (err: any) {
    console.error(err)
    // Interceptor already handles the ElMessage error prompt
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val: number) => {
  pagination.page_size = val
  fetchAnnouncements()
}

const handleCurrentChange = (val: number) => {
  pagination.page = val
  fetchAnnouncements()
}

const handleStatusChange = async (row: any) => {
  try {
    await adminApi.announcements.updateStatus(row.id, row.is_active)
    ElMessage.success('状态更新成功')
  } catch (err: any) {
    row.is_active = !row.is_active // 回滚状态
  }
}

const handleDelete = (row: any) => {
  ElMessageBox.confirm(`确定要永远删除这条官方消息「${row.title}」吗？操作不可逆！`, '警告', {
    confirmButtonText: '确定删除',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await adminApi.announcements.delete(row.id)
      ElMessage.success('删除成功')
      fetchAnnouncements()
    } catch (err: any) {
      // Error handled by interceptor
    }
  }).catch(() => {})
}

// --- Dialog Methods ---
const openCreateDialog = () => {
  form.title = ''
  form.content = ''
  form.priority = 0
  dialogVisible.value = true
  setTimeout(() => {
    formRef.value?.clearValidate()
  }, 0)
}

const handleDialogClose = (done: () => void) => {
  done()
}

const submitForm = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await adminApi.announcements.create({
          title: form.title,
          content: form.content,
          priority: form.priority
        })
        ElMessage.success('官方消息发布成功')
        dialogVisible.value = false
        fetchAnnouncements()
      } catch (err: any) {
        // Error handled by interceptor
      } finally {
        submitting.value = false
      }
    }
  })
}

// --- Init ---
onMounted(() => {
  fetchAnnouncements()
})
</script>

<style scoped>
.announcement-manage-container {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
}

.filter-container {
  margin-bottom: 20px;
  display: flex;
  gap: 15px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.form-hint {
  font-size: 12px;
  color: #909399;
  margin-left: 10px;
}
</style>
