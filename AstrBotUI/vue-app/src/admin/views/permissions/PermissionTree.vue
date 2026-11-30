<template>
  <div class="permission-tree-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>权限管理</span>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新建权限
          </el-button>
        </div>
      </template>

      <!-- Tree -->
      <el-tree
        v-loading="loading"
        :data="treeData"
        :props="{ label: 'name', children: 'children' }"
        node-key="id"
        default-expand-all
      >
        <template #default="{ node, data }">
          <div class="tree-node">
            <div class="node-info">
              <span class="node-name">{{ data.name }}</span>
              <el-tag size="small" :type="getTypeColor(data.type)" style="margin-left: 10px">
                {{ getTypeLabel(data.type) }}
              </el-tag>
              <span class="node-code">{{ data.code }}</span>
            </div>
            <div class="node-actions">
              <el-button
                size="small"
                @click.stop="handleEdit(data)"
              >
                编辑
              </el-button>
              <el-button
                size="small"
                type="danger"
                @click.stop="handleDelete(data)"
              >
                删除
              </el-button>
            </div>
          </div>
        </template>
      </el-tree>
    </el-card>

    <!-- Permission Form Dialog -->
    <el-dialog
      v-model="formVisible"
      :title="isEdit ? '编辑权限' : '新建权限'"
      width="600px"
      @close="handleClose"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="权限名称" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入权限名称"
          />
        </el-form-item>

        <el-form-item label="权限代码" prop="code">
          <el-input
            v-model="form.code"
            placeholder="例如: user:create"
          />
        </el-form-item>

        <el-form-item label="权限类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择权限类型">
            <el-option label="菜单" value="menu" />
            <el-option label="按钮" value="button" />
            <el-option label="API" value="api" />
          </el-select>
        </el-form-item>

        <el-form-item v-if="form.type === 'menu'" label="路由路径" prop="path">
          <el-input
            v-model="form.path"
            placeholder="例如: /users"
          />
        </el-form-item>

        <el-form-item v-if="form.type === 'menu'" label="组件路径" prop="component">
          <el-input
            v-model="form.component"
            placeholder="例如: views/users/UserList.vue"
          />
        </el-form-item>

        <el-form-item v-if="form.type === 'menu'" label="图标" prop="icon">
          <el-input
            v-model="form.icon"
            placeholder="例如: User"
          />
        </el-form-item>

        <el-form-item label="父权限" prop="parent_id">
          <el-tree-select
            v-model="form.parent_id"
            :data="treeData"
            :props="{ label: 'name', children: 'children' }"
            node-key="id"
            check-strictly
            clearable
            placeholder="请选择父权限（可选）"
          />
        </el-form-item>

        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="form.sort_order"
            :min="0"
            :max="9999"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { adminApi } from '../../api/admin'
import type { Permission } from '../../types/api'

// State
const loading = ref(false)
const treeData = ref<any[]>([])
const formVisible = ref(false)
const currentPermission = ref<Permission | null>(null)
const formRef = ref<FormInstance>()
const submitting = ref(false)

const form = reactive({
  name: '',
  code: '',
  type: 'menu' as 'menu' | 'button' | 'api',
  path: '',
  component: '',
  icon: '',
  parent_id: null as number | null,
  sort_order: 0
})

// Computed
const isEdit = computed(() => !!currentPermission.value)

// Validation rules
const rules: FormRules = {
  name: [
    { required: true, message: '请输入权限名称', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入权限代码', trigger: 'blur' },
    { pattern: /^[a-z]+:[a-z]+$/, message: '权限代码格式: resource:action', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择权限类型', trigger: 'change' }
  ]
}

// Methods
const fetchPermissionTree = async () => {
  loading.value = true
  try {
    const response = await adminApi.getPermissionTree()
    treeData.value = response.tree || []
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '获取权限树失败')
  } finally {
    loading.value = false
  }
}

const getTypeLabel = (type: string) => {
  const labels: Record<string, string> = {
    menu: '菜单',
    button: '按钮',
    api: 'API'
  }
  return labels[type] || type
}

const getTypeColor = (type: string) => {
  const colors: Record<string, any> = {
    menu: 'primary',
    button: 'success',
    api: 'warning'
  }
  return colors[type] || ''
}

const resetForm = () => {
  form.name = ''
  form.code = ''
  form.type = 'menu'
  form.path = ''
  form.component = ''
  form.icon = ''
  form.parent_id = null
  form.sort_order = 0
  formRef.value?.clearValidate()
}

const handleCreate = () => {
  currentPermission.value = null
  resetForm()
  formVisible.value = true
}

const handleEdit = (permission: Permission) => {
  currentPermission.value = permission
  form.name = permission.name
  form.code = permission.code
  form.type = permission.type as any
  form.path = permission.path || ''
  form.component = permission.component || ''
  form.icon = permission.icon || ''
  form.parent_id = permission.parent_id || null
  form.sort_order = permission.sort_order || 0
  formVisible.value = true
}

const handleDelete = async (permission: Permission) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除权限 "${permission.name}" 吗？`,
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await adminApi.deletePermission(permission.id)
    ElMessage.success('删除成功')
    fetchPermissionTree()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '删除失败')
    }
  }
}

const handleClose = () => {
  formVisible.value = false
  resetForm()
}

const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    const data: any = {
      name: form.name,
      code: form.code,
      type: form.type,
      sort_order: form.sort_order
    }

    if (form.parent_id) {
      data.parent_id = form.parent_id
    }

    if (form.type === 'menu') {
      data.path = form.path
      data.component = form.component
      data.icon = form.icon
    }

    if (isEdit.value && currentPermission.value) {
      await adminApi.updatePermission(currentPermission.value.id, data)
      ElMessage.success('更新成功')
    } else {
      await adminApi.createPermission(data)
      ElMessage.success('创建成功')
    }

    formVisible.value = false
    fetchPermissionTree()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '操作失败')
  } finally {
    submitting.value = false
  }
}

// Lifecycle
onMounted(() => {
  fetchPermissionTree()
})
</script>

<style scoped>
.permission-tree-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tree-node {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  padding-right: 20px;
}

.node-info {
  display: flex;
  align-items: center;
  flex: 1;
}

.node-name {
  font-weight: 500;
}

.node-code {
  margin-left: 10px;
  color: #909399;
  font-size: 12px;
}

.node-actions {
  display: flex;
  gap: 5px;
}
</style>
