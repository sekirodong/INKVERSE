<template>
  <div class="profile-review-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户资料审核</span>
          <el-tag type="warning">待审核: {{ pagination.total }}</el-tag>
        </div>
      </template>

      <!-- 资料列表 -->
      <div v-loading="loading">
        <el-empty v-if="profiles.length === 0 && !loading" description="暂无待审核资料" />
        
        <div class="profile-list" v-else>
          <el-card
            v-for="profile in profiles"
            :key="profile.id"
            class="profile-card"
            shadow="hover"
          >
            <div class="profile-content">
              <div class="profile-info">
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="用户ID">{{ profile.user_id }}</el-descriptions-item>
                  <el-descriptions-item label="昵称">{{ profile.nickname }}</el-descriptions-item>
                  <el-descriptions-item label="性别">
                    <el-tag :type="profile.gender === 'male' ? 'primary' : 'danger'" size="small">
                      {{ profile.gender === 'male' ? '男' : '女' }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="年龄">{{ profile.age }}岁</el-descriptions-item>
                  <el-descriptions-item label="地区">{{ profile.location }}</el-descriptions-item>
                  <el-descriptions-item label="MBTI">
                    <el-tag v-if="profile.mbti_type" type="success" size="small">
                      {{ profile.mbti_type }}
                    </el-tag>
                    <span v-else>未填写</span>
                  </el-descriptions-item>
                  <el-descriptions-item label="兴趣爱好" :span="2">
                    <el-tag
                      v-for="interest in profile.interests"
                      :key="interest"
                      size="small"
                      class="interest-tag"
                    >
                      {{ interest }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="提交时间" :span="2">
                    {{ profile.created_at }}
                  </el-descriptions-item>
                </el-descriptions>
              </div>

              <div class="profile-actions">
                <el-button
                  type="success"
                  @click="handleApprove(profile)"
                  :loading="approving === profile.id"
                >
                  批准
                </el-button>
                <el-button
                  type="danger"
                  @click="handleReject(profile)"
                  :loading="rejecting === profile.id"
                >
                  拒绝
                </el-button>
              </div>
            </div>
          </el-card>
        </div>
      </div>

      <!-- 分页 -->
      <el-pagination
        v-if="profiles.length > 0"
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[5, 10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadProfiles"
        @current-change="loadProfiles"
        class="pagination"
      />
    </el-card>

    <!-- 拒绝原因对话框 -->
    <el-dialog
      v-model="rejectDialogVisible"
      title="拒绝资料"
      width="500px"
    >
      <el-form :model="rejectForm" :rules="rejectRules" ref="rejectFormRef" label-width="100px">
        <el-form-item label="拒绝原因" prop="reason">
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            :rows="4"
            placeholder="请输入拒绝原因（必填）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmReject" :loading="submitting">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { adminApi } from '../../api/admin'

interface PeachBlossomProfile {
  id: number
  user_id: number
  nickname: string
  gender: string
  age: number
  location: string
  interests: string[]
  mbti_type?: string
  status: string
  created_at: string
}

const loading = ref(false)
const approving = ref<number | null>(null)
const rejecting = ref<number | null>(null)
const submitting = ref(false)
const rejectDialogVisible = ref(false)
const rejectFormRef = ref<FormInstance>()

const profiles = ref<PeachBlossomProfile[]>([])
const currentProfile = ref<PeachBlossomProfile | null>(null)

const pagination = reactive({
  page: 1,
  page_size: 10,
  total: 0
})

const rejectForm = reactive({
  reason: ''
})

const rejectRules: FormRules = {
  reason: [
    { required: true, message: '请输入拒绝原因', trigger: 'blur' },
    { min: 5, message: '拒绝原因至少5个字符', trigger: 'blur' }
  ]
}

const loadProfiles = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      status: 'pending'
    }
    const response = await adminApi.getPendingProfiles(params)
    profiles.value = response.data.profiles
    pagination.total = response.data.pagination.total
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载失败')
  } finally {
    loading.value = false
  }
}

const handleApprove = async (profile: PeachBlossomProfile) => {
  try {
    await ElMessageBox.confirm(
      `确定要批准用户 ${profile.nickname} 的资料吗？`,
      '确认批准',
      {
        type: 'success',
        confirmButtonText: '确定',
        cancelButtonText: '取消'
      }
    )

    approving.value = profile.id
    await adminApi.approveProfile(profile.id)
    ElMessage.success('批准成功')
    loadProfiles()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.error || '批准失败')
    }
  } finally {
    approving.value = null
  }
}

const handleReject = (profile: PeachBlossomProfile) => {
  currentProfile.value = profile
  rejectForm.reason = ''
  rejectDialogVisible.value = true
}

const confirmReject = async () => {
  if (!rejectFormRef.value || !currentProfile.value) return

  await rejectFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    rejecting.value = currentProfile.value!.id

    try {
      await adminApi.rejectProfile(currentProfile.value!.id, {
        reason: rejectForm.reason
      })
      ElMessage.success('拒绝成功')
      rejectDialogVisible.value = false
      loadProfiles()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '拒绝失败')
    } finally {
      submitting.value = false
      rejecting.value = null
    }
  })
}

onMounted(() => {
  loadProfiles()
})
</script>

<style scoped>
.profile-review-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.profile-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.profile-card {
  margin-bottom: 0;
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.profile-info {
  flex: 1;
}

.profile-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.interest-tag {
  margin-right: 8px;
  margin-bottom: 4px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
