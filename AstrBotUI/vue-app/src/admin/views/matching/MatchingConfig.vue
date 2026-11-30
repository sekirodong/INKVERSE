<template>
  <div class="matching-config-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>匹配算法配置</span>
          <el-button type="primary" @click="handleSave" :loading="saving">
            保存配置
          </el-button>
        </div>
      </template>

      <el-form
        :model="config"
        :rules="rules"
        ref="formRef"
        label-width="150px"
        v-loading="loading"
      >
        <el-divider content-position="left">权重配置</el-divider>
        
        <el-form-item label="MBTI兼容性权重" prop="mbti_weight">
          <el-slider
            v-model="config.mbti_weight"
            :min="0"
            :max="100"
            :step="5"
            show-input
            :marks="marks"
          />
          <el-text type="info" size="small">
            MBTI性格类型匹配的权重，范围0-100
          </el-text>
        </el-form-item>

        <el-form-item label="地理距离权重" prop="distance_weight">
          <el-slider
            v-model="config.distance_weight"
            :min="0"
            :max="100"
            :step="5"
            show-input
            :marks="marks"
          />
          <el-text type="info" size="small">
            地理位置距离的权重，范围0-100
          </el-text>
        </el-form-item>

        <el-form-item label="年龄范围权重" prop="age_weight">
          <el-slider
            v-model="config.age_weight"
            :min="0"
            :max="100"
            :step="5"
            show-input
            :marks="marks"
          />
          <el-text type="info" size="small">
            年龄差异的权重，范围0-100
          </el-text>
        </el-form-item>

        <el-form-item label="兴趣匹配权重" prop="interests_weight">
          <el-slider
            v-model="config.interests_weight"
            :min="0"
            :max="100"
            :step="5"
            show-input
            :marks="marks"
          />
          <el-text type="info" size="small">
            共同兴趣爱好的权重，范围0-100
          </el-text>
        </el-form-item>

        <el-divider content-position="left">限制条件</el-divider>

        <el-form-item label="最大距离(公里)" prop="max_distance_km">
          <el-input-number
            v-model="config.max_distance_km"
            :min="1"
            :max="10000"
            :step="10"
          />
          <el-text type="info" size="small">
            匹配的最大地理距离限制，单位：公里
          </el-text>
        </el-form-item>

        <el-form-item label="年龄范围(岁)" prop="age_range">
          <el-input-number
            v-model="config.age_range"
            :min="1"
            :max="50"
            :step="1"
          />
          <el-text type="info" size="small">
            匹配的年龄差异范围，单位：岁
          </el-text>
        </el-form-item>

        <el-divider />

        <el-alert
          title="权重说明"
          type="info"
          :closable="false"
          show-icon
        >
          <template #default>
            <ul class="weight-tips">
              <li>所有权重值范围为0-100，数值越大表示该因素在匹配中的重要性越高</li>
              <li>权重总和不需要等于100，系统会自动归一化处理</li>
              <li>修改配置后会清除现有的匹配缓存，新的匹配将使用新配置</li>
              <li>建议根据用户反馈和匹配效果定期调整权重参数</li>
            </ul>
          </template>
        </el-alert>

        <el-form-item class="weight-summary">
          <el-card shadow="never">
            <template #header>
              <span>当前权重分布</span>
            </template>
            <div class="weight-chart">
              <div class="weight-item">
                <span class="weight-label">MBTI兼容性</span>
                <el-progress
                  :percentage="getPercentage(config.mbti_weight)"
                  :color="progressColor"
                />
                <span class="weight-value">{{ config.mbti_weight }}</span>
              </div>
              <div class="weight-item">
                <span class="weight-label">地理距离</span>
                <el-progress
                  :percentage="getPercentage(config.distance_weight)"
                  :color="progressColor"
                />
                <span class="weight-value">{{ config.distance_weight }}</span>
              </div>
              <div class="weight-item">
                <span class="weight-label">年龄范围</span>
                <el-progress
                  :percentage="getPercentage(config.age_weight)"
                  :color="progressColor"
                />
                <span class="weight-value">{{ config.age_weight }}</span>
              </div>
              <div class="weight-item">
                <span class="weight-label">兴趣匹配</span>
                <el-progress
                  :percentage="getPercentage(config.interests_weight)"
                  :color="progressColor"
                />
                <span class="weight-value">{{ config.interests_weight }}</span>
              </div>
            </div>
          </el-card>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { adminApi } from '../../api/admin'

interface MatchingConfig {
  mbti_weight: number
  distance_weight: number
  age_weight: number
  interests_weight: number
  max_distance_km: number
  age_range: number
}

const loading = ref(false)
const saving = ref(false)
const formRef = ref<FormInstance>()

const config = reactive<MatchingConfig>({
  mbti_weight: 30,
  distance_weight: 25,
  age_weight: 20,
  interests_weight: 25,
  max_distance_km: 100,
  age_range: 10
})

const marks = {
  0: '0',
  25: '25',
  50: '50',
  75: '75',
  100: '100'
}

const progressColor = '#409eff'

const rules: FormRules = {
  mbti_weight: [
    { required: true, message: '请设置MBTI权重', trigger: 'blur' },
    { type: 'number', min: 0, max: 100, message: '权重范围0-100', trigger: 'blur' }
  ],
  distance_weight: [
    { required: true, message: '请设置距离权重', trigger: 'blur' },
    { type: 'number', min: 0, max: 100, message: '权重范围0-100', trigger: 'blur' }
  ],
  age_weight: [
    { required: true, message: '请设置年龄权重', trigger: 'blur' },
    { type: 'number', min: 0, max: 100, message: '权重范围0-100', trigger: 'blur' }
  ],
  interests_weight: [
    { required: true, message: '请设置兴趣权重', trigger: 'blur' },
    { type: 'number', min: 0, max: 100, message: '权重范围0-100', trigger: 'blur' }
  ],
  max_distance_km: [
    { required: true, message: '请设置最大距离', trigger: 'blur' },
    { type: 'number', min: 1, message: '最大距离至少1公里', trigger: 'blur' }
  ],
  age_range: [
    { required: true, message: '请设置年龄范围', trigger: 'blur' },
    { type: 'number', min: 1, message: '年龄范围至少1岁', trigger: 'blur' }
  ]
}

const totalWeight = computed(() => {
  return config.mbti_weight + config.distance_weight + config.age_weight + config.interests_weight
})

const getPercentage = (weight: number): number => {
  if (totalWeight.value === 0) return 0
  return Math.round((weight / totalWeight.value) * 100)
}

const loadConfig = async () => {
  loading.value = true
  try {
    const response = await adminApi.getMatchingConfig()
    Object.assign(config, response.data)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.error || '加载配置失败')
  } finally {
    loading.value = false
  }
}

const handleSave = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    saving.value = true
    try {
      await adminApi.updateMatchingConfig(config)
      ElMessage.success('配置保存成功，匹配缓存已清除')
      loadConfig()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.error || '保存失败')
    } finally {
      saving.value = false
    }
  })
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.matching-config-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-form-item {
  margin-bottom: 32px;
}

.el-slider {
  margin-right: 16px;
}

.weight-tips {
  margin: 0;
  padding-left: 20px;
  line-height: 1.8;
}

.weight-tips li {
  margin-bottom: 8px;
}

.weight-summary {
  margin-top: 24px;
}

.weight-chart {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.weight-item {
  display: grid;
  grid-template-columns: 120px 1fr 60px;
  align-items: center;
  gap: 16px;
}

.weight-label {
  font-weight: 500;
  color: #606266;
}

.weight-value {
  text-align: right;
  font-weight: 600;
  color: #409eff;
}
</style>
