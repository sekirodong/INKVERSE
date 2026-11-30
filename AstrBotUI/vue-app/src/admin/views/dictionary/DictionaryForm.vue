<template>
  <el-dialog
    v-model="dialogVisible"
    :title="isEdit ? '编辑字典项' : '新建字典项'"
    width="600px"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="100px"
    >
      <el-form-item label="字典类型" prop="type">
        <el-input
          v-model="form.type"
          placeholder="例如: order_status"
        />
      </el-form-item>

      <el-form-item label="字典代码" prop="code">
        <el-input
          v-model="form.code"
          placeholder="例如: pending"
        />
      </el-form-item>

      <el-form-item label="显示标签" prop="label">
        <el-input
          v-model="form.label"
          placeholder="例如: 待处理"
        />
      </el-form-item>

      <el-form-item label="字典值" prop="value">
        <el-input
          v-model="form.value"
          placeholder="字典值（可选）"
        />
      </el-form-item>

      <el-form-item label="排序" prop="sort_order">
        <el-input-number
          v-model="form.sort_order"
          :min="0"
          :max="9999"
        />
      </el-form-item>

      <el-form-item label="备注" prop="remark">
        <el-input
          v-model="form.remark"
          type="textarea"
          :rows="3"
          placeholder="备注信息（可选）"
        />
      </el-form-item>

      <el-form-item label="启用状态" prop="is_enabled">
        <el-switch
          v-model="form.is_enabled"
          active-text="启用"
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
import type { Dictionary } from '../../types/api'

// Props
const props = defineProps<{
  visible: boolean
  dictionary: Dictionary | null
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
  type: '',
  code: '',
  label: '',
  value: '',
  sort_order: 0,
  remark: '',
  is_enabled: true
})

// Computed
const dialogVisible = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value)
})

const isEdit = computed(() => !!props.dictionary)

// Validation rules
const rules: FormRules = {
  type: [
    { required: true, message: '请输入字典类型', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入字典代码', trigger: 'blur' }
  ],
  label: [
    { required: true, message: '请输入显示标签', trigger: 'blur' }
  ]
}

// Methods
const resetForm = () => {
  form.type = ''
  form.code = ''
  form.label = ''
  form.value = ''
  form.sort_order = 0
  form.remark = ''
  form.is_enabled = true
  formRef.value?.clearValidate()
}

const loadDictionary = () => {
  if (props.dictionary) {
    form.type = props.dictionary.type
    form.code = props.dictionary.code
    form.label = props.dictionary.label
    form.value = props.dictionary.value || ''
    form.sort_order = props.dictionary.sort_order || 0
    form.remark = props.dictionary.remark || ''
    form.is_enabled = props.dictionary.is_enabled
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
      type: form.type,
      code: form.code,
      label: form.label,
      sort_order: form.sort_order,
      is_enabled: form.is_enabled
    }

    if (form.value) {
      data.value = form.value
    }

    if (form.remark) {
      data.remark = form.remark
    }

    if (isEdit.value && props.dictionary) {
      await adminApi.updateDictionary(props.dictionary.id, data)
      ElMessage.success('更新成功')
    } else {
      await adminApi.createDictionary(data)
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
    loadDictionary()
  }
})
</script>
