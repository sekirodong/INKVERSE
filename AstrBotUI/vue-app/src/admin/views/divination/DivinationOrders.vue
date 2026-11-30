<template>
  <div class="divination-orders-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>占卜订单查询</span>
          <el-button type="success" @click="handleExport" :loading="exporting">
            导出CSV
          </el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="占卜类型">
          <el-select v-model="searchForm.divination_type" placeholder="选择类型" clearable>
            <el-option label="MBTI" value="MBTI" />
            <el-option label="塔罗" value="Tarot" />
            <el-option label="八字" value="Bazi" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户ID">
          <el-input v-model="searchForm.user_id" placeholder="输入用户ID" clearable />
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadOrders">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="orders" border stripe v-loading="loading">
        <el-table-column prop="id" label="订单ID" width="100" />
        <el-table-column prop="user_id" label="用户ID" width="100" />
        <el-table-column prop="divination_type" label="占卜类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getTypeTagType(row.divination_type)">
              {{ getTypeName(row.divination_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="result" label="结果摘要" min-width="200">
          <template #default="{ row }">
            <el-text truncated>{{ getResultSummary(row) }}</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleViewDetail(row)">
              查看详情
            </el-button>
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
        @size-change="loadOrders"
        @current-change="loadOrders"
        class="pagination"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="订单详情"
      width="700px"
    >
      <el-descriptions :column="2" border v-if="currentOrder">
        <el-descriptions-item label="订单ID">{{ currentOrder.id }}</el-descriptions-item>
        <el-descriptions-item label="用户ID">{{ currentOrder.user_id }}</el-descriptions-item>
        <el-descriptions-item label="占卜类型">
          <el-tag :type="getTypeTagType(currentOrder.divination_type)">
            {{ getTypeName(currentOrder.divination_type) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ currentOrder.created_at }}</el-descriptions-item>
        <el-descriptions-item label="结果详情" :span="2">
          <pre class="result-detail">{{ JSON.stringify(currentOrder.result, null, 2) }}</pre>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '../../api/admin'

interface DivinationOrder {
  id: number
  user_id: number
  divination_type: string
  result: any
  created_at: string
}

const loading = ref(false)
const exporting = ref(false)
const detailVisible = ref(false)
const currentOrder = ref<DivinationOrder | null>(null)

const orders = ref<DivinationOrder[]>([])
const dateRange = ref<[string, string] | null>(null)

const searchForm = reactive({
  divination_type: '',
  user_id: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const loadOrders = async () => {
  loading.value = true
  try {
    const params: any = {
      page: pagination.page,
      page_size: pagination.page_size
    }

    if (searchForm.divination_type) {
      params.divination_type = searchForm.divination_type
    }
    if (searchForm.user_id) {
      params.user_id = parseInt(searchForm.user_id)
    }
    if (dateRange.value) {
      params.start_time = dateRange.value[0]
      params.end_time = dateRange.value[1]
    }

    const response = await adminApi.getDivinationOrders(params)
    orders.value = response.items || []
    pagination.total = response.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.divination_type = ''
  searchForm.user_id = ''
  dateRange.value = null
  pagination.page = 1
  loadOrders()
}

const handleExport = async () => {
  exporting.value = true
  try {
    const params: any = {}

    if (searchForm.divination_type) {
      params.divination_type = searchForm.divination_type
    }
    if (searchForm.user_id) {
      params.user_id = parseInt(searchForm.user_id)
    }
    if (dateRange.value) {
      params.start_time = dateRange.value[0]
      params.end_time = dateRange.value[1]
    }

    const blob = await adminApi.exportDivinationOrders(params)
    
    // 创建下载链接
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `divination_orders_${Date.now()}.csv`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('导出成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '导出失败')
  } finally {
    exporting.value = false
  }
}

const handleViewDetail = (row: DivinationOrder) => {
  currentOrder.value = row
  detailVisible.value = true
}

const getTypeName = (type: string): string => {
  const typeMap: Record<string, string> = {
    'MBTI': 'MBTI',
    'Tarot': '塔罗',
    'Bazi': '八字'
  }
  return typeMap[type] || type
}

const getTypeTagType = (type: string): string => {
  const tagMap: Record<string, string> = {
    'MBTI': 'primary',
    'Tarot': 'success',
    'Bazi': 'warning'
  }
  return tagMap[type] || 'info'
}

const getResultSummary = (order: DivinationOrder): string => {
  if (!order.result) return '无结果'
  
  if (typeof order.result === 'string') {
    return order.result.substring(0, 50) + '...'
  }
  
  if (order.divination_type === 'MBTI' && order.result.mbti_type) {
    return `MBTI类型: ${order.result.mbti_type}`
  }
  
  if (order.divination_type === 'Tarot' && order.result.cards) {
    return `抽取卡牌: ${order.result.cards.length}张`
  }
  
  return JSON.stringify(order.result).substring(0, 50) + '...'
}

onMounted(() => {
  loadOrders()
})
</script>

<style scoped>
.divination-orders-container {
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

.result-detail {
  max-height: 400px;
  overflow-y: auto;
  background-color: #f5f7fa;
  padding: 10px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.5;
}
</style>
