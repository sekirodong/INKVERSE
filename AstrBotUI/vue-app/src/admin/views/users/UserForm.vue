<template>
  <el-dialog
    v-model="dialogVisible"
    :title="isEdit ? '编辑用户' : '新建用户'"
    width="600px"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="100px"
    >
      <el-form-item label="用户名" prop="username">
        <el-input
          v-model="form.username"
          placeholder="请输入用户名"
          :disabled="isEdit"
        />
      </el-form-item>

      <el-form-item label="邮箱" prop="email">
        <el-input
          v-model="form.email"
          placeholder="请输入邮箱"
          type="email"
        />
      </el-form-item>

      <el-form-item v-if="!isEdit" label="密码" prop="password">
        <el-input
          v-model="form.password"
          placeholder="请输入密码"
          type="password"
          show-password
        />
      </el-form-item>

      <el-form-item v-if="!isEdit" label="确认密码" prop="confirm_password">
        <el-input
          v-model="form.confirm_password"
          placeholder="请再次输入密码"
          type="password"
          show-password
        />
      </el-form-item>

      <el-form-item v-if="isEdit" label="新密码" prop="password">
        <el-input
          v-model="form.password"
          placeholder="留空则不修改密码"
          type="password"
          show-password
        />
      </el-form-item>

      <el-form-item v-if="isEdit && form.password" label="确认新密码" prop="confirm_password">
        <el-input
          v-model="form.confirm_password"
          placeholder="请再次输入新密码"
          type="password"
          show-password
        />
      </el-form-item>

      <el-form-item label="状态" prop="is_active">
        <el-switch
          v-model="form.is_active"
          active-text="激活"
          inactive-text="禁用"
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
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { adminApi } from '../../api/admin'
import type { AdminUser } from '../../types/api'

// Props
const props = defineProps<{
  visible: boolean
  user: AdminUser | null
}>()

// Emits
const emit = defineEmits<{
  'update:visible': [value: boolean]
  'success': []
}>()

// State
const formRef = ref<FormInstance>()
const submitting = ref(false)

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirm_password: '',
  is_active: true
})

// Computed
const dialogVisible = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value)
})

const isEdit = computed(() => !!props.user)

// Validation rules
const validatePassword = (rule: any, value: any, callback: any) => {
  if (!isEdit.value && !value) {
    callback(new Error('请输入密码'))
  } else if (value && value.length < 6) {
    callback(new Error('密码长度不能少于6位'))
  } else {
    callback()
  }
}

const validateConfirmPassword = (rule: any, value: any, callback: any) => {
  if (!isEdit.value && !value) {
    callback(new Error('请再次输入密码'))
  } else if (form.password && value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度在 3 到 50 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { validator: validatePassword, trigger: 'blur' }
  ],
  confirm_password: [
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

// Methods
const resetForm = () => {
  form.username = ''
  form.email = ''
  form.password = ''
  form.confirm_password = ''
  form.is_active = true
  formRef.value?.clearValidate()
}

const loadUser = () => {
  if (props.user) {
    form.username = props.user.username
    form.email = props.user.email
    form.is_active = props.user.is_active
    form.password = ''
    form.confirm_password = ''
  } else {
    resetForm()
  }
}

const handleClose = () => {
  dialogVisible.value = false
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
      email: form.email,
      is_active: form.is_active
    }

    if (!isEdit.value) {
      data.username = form.username
      data.password = form.password
    } else if (form.password) {
      data.password = form.password
    }

    if (isEdit.value && props.user) {
      await adminApi.updateUser(props.user.id, data)
      ElMessage.success('更新成功')
    } else {
      await adminApi.createUser(data)
      ElMessage.success('创建成功')
    }

    emit('success')
    handleClose()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '操作失败')
  } finally {
    submitting.value = false
  }
}

// Watch
watch(() => props.visible, (visible) => {
  if (visible) {
    loadUser()
  }
})
</script>

<style scoped>
/* Add any custom styles here */
</style>
