<template>
  <div class="user-list-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新建用户
          </el-button>
        </div>
      </template>

      <!-- Search Bar -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="用户名">
          <el-input
            v-model="searchForm.username"
            placeholder="请输入用户名"
            clearable
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input
            v-model="searchForm.email"
            placeholder="请输入邮箱"
            clearable
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select
            v-model="searchForm.is_active"
            placeholder="请选择状态"
            clearable
            @clear="handleSearch"
          >
            <el-option label="激活" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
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
        <el-table-column prop="username" label="用户名" width="150" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="ink_coins" label="墨币" width="120">
          <template #default="{ row }">
            <el-tag type="warning">{{ row.ink_coins || 0 }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="角色" width="200">
          <template #default="{ row }">
            <div v-if="row.roles && row.roles.length > 0">
              <template v-if="typeof row.roles[0] === 'object'">
                <!-- 如果是对象数组，显示角色名称 -->
                <el-tag
                  v-for="role in row.roles"
                  :key="role.id"
                  size="small"
                  style="margin-right: 5px"
                >
                  {{ role.name || role.id }}
                </el-tag>
              </template>
              <template v-else>
                <!-- 如果是ID数组或其他格式，显示ID -->
                <el-tag
                  v-for="(roleId, index) in row.roles"
                  :key="index"
                  size="small"
                  style="margin-right: 5px"
                >
                  {{ roleId }}
                </el-tag>
              </template>
            </div>
            <span v-else style="color: #999">无角色</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '激活' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="350">
          <template #default="{ row }">
            <el-button
              size="small"
              @click="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              size="small"
              type="warning"
              @click="handleAssignRoles(row)"
            >
              分配角色
            </el-button>
            <el-button
              size="small"
              type="success"
              @click="handleUpdateInkCoins(row)"
            >
              墨币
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

    <!-- User Form Dialog -->
    <UserForm
      v-model:visible="formVisible"
      :user="currentUser"
      @success="handleFormSuccess"
    />

    <!-- Role Assignment Dialog -->
    <el-dialog
      v-model="roleDialogVisible"
      title="分配角色"
      width="500px"
    >
      <el-form :model="roleForm" label-width="80px">
        <el-form-item label="用户">
          <el-input :value="currentUser?.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-select
            v-model="roleForm.role_ids"
            multiple
            placeholder="请选择角色"
            style="width: 100%"
          >
            <el-option
              v-for="role in allRoles"
              :key="role.id"
              :label="role.name"
              :value="role.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRoleSubmit" :loading="roleSubmitting">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- Ink Coins Dialog -->
    <el-dialog
      v-model="inkCoinsDialogVisible"
      title="管理墨币"
      width="500px"
    >
      <el-form :model="inkCoinsForm" label-width="100px">
        <el-form-item label="用户">
          <el-input :value="currentUser?.username" disabled />
        </el-form-item>
        <el-form-item label="当前余额">
          <el-input :value="currentUser?.ink_coins || 0" disabled>
            <template #append>墨币</template>
          </el-input>
        </el-form-item>
        <el-form-item label="操作类型">
          <el-radio-group v-model="inkCoinsForm.operation">
            <el-radio value="set">设置为</el-radio>
            <el-radio value="add">增加</el-radio>
            <el-radio value="subtract">减少</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number
            v-model="inkCoinsForm.ink_coins"
            :min="0"
            :max="999999"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="预计余额">
          <el-input :value="calculateNewBalance()" disabled>
            <template #append>墨币</template>
          </el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="inkCoinsDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleInkCoinsSubmit" :loading="inkCoinsSubmitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { adminApi } from '../../api/admin'
import UserForm from './UserForm.vue'
import type { AdminUser, Role } from '../../types/api'

// State
const loading = ref(false)
const tableData = ref<AdminUser[]>([])
const formVisible = ref(false)
const currentUser = ref<AdminUser | null>(null)
const roleDialogVisible = ref(false)
const roleSubmitting = ref(false)
const allRoles = ref<Role[]>([])
const inkCoinsDialogVisible = ref(false)
const inkCoinsSubmitting = ref(false)

// Search form
const searchForm = reactive({
  username: '',
  email: '',
  is_active: undefined as boolean | undefined
})

// Pagination
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// Role form
const roleForm = reactive({
  role_ids: [] as number[]
})

// Ink coins form
const inkCoinsForm = reactive({
  ink_coins: 0,
  operation: 'set' as 'set' | 'add' | 'subtract'
})

// Methods
const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...searchForm
    }
    const response = await adminApi.getUsers(params)
    tableData.value = response.users || []
    pagination.total = response.pagination?.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '获取用户列表失败')
  } finally {
    loading.value = false
  }
}

const fetchRoles = async () => {
  try {
    const response = await adminApi.getRoles({ page: 1, page_size: 100 })
    allRoles.value = response.roles || []
  } catch (error: any) {
    ElMessage.error('获取角色列表失败')
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchUsers()
}

const handleReset = () => {
  searchForm.username = ''
  searchForm.email = ''
  searchForm.is_active = undefined
  handleSearch()
}

const handleCreate = () => {
  currentUser.value = null
  formVisible.value = true
}

const handleEdit = (user: AdminUser) => {
  currentUser.value = user
  formVisible.value = true
}

const handleDelete = async (user: AdminUser) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 "${user.username}" 吗？`,
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await adminApi.deleteUser(user.id)
    ElMessage.success('删除成功')
    fetchUsers()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const handleAssignRoles = (user: AdminUser) => {
  currentUser.value = user
  
  // 安全地提取角色ID，处理不同的roles格式
  if (user.roles && user.roles.length > 0) {
    if (typeof user.roles[0] === 'object') {
      // 如果是对象数组，提取id字段
      roleForm.role_ids = user.roles.map((r: any) => r.id).filter((id: any) => id != null)
    } else {
      // 如果是ID数组或其他格式，直接使用
      roleForm.role_ids = user.roles.filter((id: any) => id != null)
    }
  } else {
    roleForm.role_ids = []
  }
  
  roleDialogVisible.value = true
}

const handleRoleSubmit = async () => {
  if (!currentUser.value) return
  
  roleSubmitting.value = true
  try {
    await adminApi.assignRoles(currentUser.value.id, {
      role_ids: roleForm.role_ids
    })
    ElMessage.success('角色分配成功')
    roleDialogVisible.value = false
    fetchUsers()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '角色分配失败')
  } finally {
    roleSubmitting.value = false
  }
}

const handleUpdateInkCoins = (user: AdminUser) => {
  currentUser.value = user
  inkCoinsForm.ink_coins = 0
  inkCoinsForm.operation = 'set'
  inkCoinsDialogVisible.value = true
}

const calculateNewBalance = () => {
  if (!currentUser.value) return 0
  
  const currentBalance = currentUser.value.ink_coins || 0
  const amount = inkCoinsForm.ink_coins || 0
  
  switch (inkCoinsForm.operation) {
    case 'set':
      return amount
    case 'add':
      return currentBalance + amount
    case 'subtract':
      return Math.max(0, currentBalance - amount)
    default:
      return currentBalance
  }
}

const handleInkCoinsSubmit = async () => {
  if (!currentUser.value) return
  
  inkCoinsSubmitting.value = true
  try {
    await adminApi.updateInkCoins(currentUser.value.id, {
      ink_coins: inkCoinsForm.ink_coins,
      operation: inkCoinsForm.operation
    })
    ElMessage.success('墨币更新成功')
    inkCoinsDialogVisible.value = false
    fetchUsers()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '墨币更新失败')
  } finally {
    inkCoinsSubmitting.value = false
  }
}

const handleFormSuccess = () => {
  formVisible.value = false
  fetchUsers()
}

const handleSizeChange = () => {
  fetchUsers()
}

const handlePageChange = () => {
  fetchUsers()
}

const formatDate = (dateString: string) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// Lifecycle
onMounted(() => {
  fetchUsers()
  fetchRoles()
})
</script>

<style scoped>
.user-list-container {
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
