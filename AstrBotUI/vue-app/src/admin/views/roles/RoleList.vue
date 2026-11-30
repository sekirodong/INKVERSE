<template>
  <div class="role-list-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>角色管理</span>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新建角色
          </el-button>
        </div>
      </template>

      <!-- Table -->
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="角色名称" width="200" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="280">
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
              @click="handleAssignPermissions(row)"
            >
              分配权限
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

    <!-- Role Form Dialog -->
    <RoleForm
      v-model:visible="formVisible"
      :role="currentRole"
      @success="handleFormSuccess"
    />

    <!-- Permission Assignment Dialog -->
    <el-dialog
      v-model="permissionDialogVisible"
      title="分配权限"
      width="600px"
    >
      <el-form label-width="80px">
        <el-form-item label="角色">
          <el-input :value="currentRole?.name" disabled />
        </el-form-item>
        <el-form-item label="权限">
          <el-tree
            ref="permissionTreeRef"
            :data="permissionTree"
            :props="{ label: 'name', children: 'children' }"
            node-key="id"
            show-checkbox
            default-expand-all
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="permissionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handlePermissionSubmit" :loading="permissionSubmitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { adminApi } from '../../api/admin'
import RoleForm from './RoleForm.vue'
import type { Role } from '../../types/api'

// State
const loading = ref(false)
const tableData = ref<Role[]>([])
const formVisible = ref(false)
const currentRole = ref<Role | null>(null)
const permissionDialogVisible = ref(false)
const permissionSubmitting = ref(false)
const permissionTree = ref<any[]>([])
const permissionTreeRef = ref()

// Pagination
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// Methods
const fetchRoles = async () => {
  loading.value = true
  try {
    const response = await adminApi.getRoles({
      page: pagination.page,
      page_size: pagination.page_size
    })
    tableData.value = response.roles || []
    pagination.total = response.pagination?.total || 0
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '获取角色列表失败')
  } finally {
    loading.value = false
  }
}

const fetchPermissionTree = async () => {
  try {
    const response = await adminApi.getPermissionTree()
    permissionTree.value = response.tree || []
  } catch (error: any) {
    ElMessage.error('获取权限树失败')
  }
}

const handleCreate = () => {
  currentRole.value = null
  formVisible.value = true
}

const handleEdit = (role: Role) => {
  currentRole.value = role
  formVisible.value = true
}

const handleDelete = async (role: Role) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除角色 "${role.name}" 吗？`,
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await adminApi.deleteRole(role.id)
    ElMessage.success('删除成功')
    fetchRoles()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const handleAssignPermissions = async (role: Role) => {
  currentRole.value = role
  
  // Fetch role details to get current permissions
  try {
    const roleDetail = await adminApi.getRole(role.id)
    const permissionIds = roleDetail.permissions?.map(p => p.id) || []
    
    permissionDialogVisible.value = true
    
    // Wait for dialog to render
    await new Promise(resolve => setTimeout(resolve, 100))
    
    // Set checked permissions
    if (permissionTreeRef.value) {
      permissionTreeRef.value.setCheckedKeys(permissionIds)
    }
  } catch (error: any) {
    ElMessage.error('获取角色权限失败')
  }
}

const handlePermissionSubmit = async () => {
  if (!currentRole.value) return
  
  permissionSubmitting.value = true
  try {
    const checkedKeys = permissionTreeRef.value.getCheckedKeys()
    const halfCheckedKeys = permissionTreeRef.value.getHalfCheckedKeys()
    const permissionIds = [...checkedKeys, ...halfCheckedKeys]
    
    await adminApi.assignPermissions(currentRole.value.id, {
      permission_ids: permissionIds
    })
    ElMessage.success('权限分配成功')
    permissionDialogVisible.value = false
    fetchRoles()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '权限分配失败')
  } finally {
    permissionSubmitting.value = false
  }
}

const handleFormSuccess = () => {
  formVisible.value = false
  fetchRoles()
}

const handleSizeChange = () => {
  fetchRoles()
}

const handlePageChange = () => {
  fetchRoles()
}

const formatDate = (dateString: string) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// Lifecycle
onMounted(() => {
  fetchRoles()
  fetchPermissionTree()
})
</script>

<style scoped>
.role-list-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
