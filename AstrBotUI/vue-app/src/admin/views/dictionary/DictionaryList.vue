<template>
  <div class="dictionary-list-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>字典管理</span>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新建字典项
          </el-button>
        </div>
      </template>

      <!-- Type Filter -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="字典类型">
          <el-input
            v-model="searchType"
            placeholder="请输入字典类型"
            clearable
            @clear="handleSearch"
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>

      <!-- Table -->
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="type" label="类型" width="150" />
        <el-table-column prop="code" label="代码" width="150" />
        <el-table-column prop="label" label="标签" width="150" />
        <el-table-column prop="value" label="值" />
        <el-table-column prop="sort_order" label="排序" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_enabled"
              @change="handleToggle(row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="{ row }">
            <el-button
              size="small"
              @click="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- Dictionary Form Dialog -->
    <DictionaryForm
      v-model:visible="formVisible"
      :dictionary="currentDictionary"
      @success="handleFormSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { adminApi } from '../../api/admin'
import DictionaryForm from './DictionaryForm.vue'
import type { Dictionary } from '../../types/api'

// State
const loading = ref(false)
const tableData = ref<Dictionary[]>([])
const formVisible = ref(false)
const currentDictionary = ref<Dictionary | null>(null)
const searchType = ref('')

// Pagination
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// Methods
const fetchDictionaries = async () => {
  loading.value = true
  try {
    const params: any = {
      page: pagination.page,
      page_size: pagination.page_size
    }
    if (searchType.value) {
      params.type = searchType.value
    }
    const response = await adminApi.getDictionaries(params)
    // 响应拦截器返回 response.data.data,所以直接访问 response.dictionaries
    tableData.value = response.dictionaries || []
    pagination.total = response.pagination?.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '获取字典列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchDictionaries()
}

const handleCreate = () => {
  currentDictionary.value = null
  formVisible.value = true
}

const handleEdit = (dictionary: Dictionary) => {
  currentDictionary.value = dictionary
  formVisible.value = true
}

const handleToggle = async (dictionary: Dictionary) => {
  try {
    await adminApi.toggleDictionary(dictionary.id)
    ElMessage.success('状态切换成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '状态切换失败')
    dictionary.is_enabled = !dictionary.is_enabled
  }
}

const handleDelete = async (dictionary: Dictionary) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除字典项 "${dictionary.label}" 吗？`,
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await adminApi.deleteDictionary(dictionary.id)
    ElMessage.success('删除成功')
    fetchDictionaries()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const handleFormSuccess = () => {
  formVisible.value = false
  fetchDictionaries()
}

const handleSizeChange = () => {
  fetchDictionaries()
}

const handlePageChange = () => {
  fetchDictionaries()
}

// Lifecycle
onMounted(() => {
  fetchDictionaries()
})
</script>

<style scoped>
.dictionary-list-container {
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
</style>
