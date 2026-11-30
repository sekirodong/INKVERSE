<template>
  <div class="relative z-10 w-full max-w-xl mx-auto px-4 pt-2 pb-12 profile-completion-screen">
    <div class="song-card px-5 sm:px-7 py-6 sm:py-7 space-y-6">
      <!-- Header -->
      <div class="text-center pb-4 border-b border-ink/10 space-y-1.5">
        <span class="song-seal text-[11px] px-2 py-0.5">档案归卷</span>
        <h1 class="text-xl font-ink font-semibold text-ink tracking-widest">完善你的灵魂档案</h1>
        <p class="text-xs text-ink-soft">填写基础信息与兴趣标签，让桃花谭精准匹配同频墨友</p>
      </div>

      <!-- 地球档案 -->
      <section class="space-y-3">
        <h2 class="text-xs font-ink font-semibold text-ink tracking-wider">地球档案</h2>
        <div class="space-y-2.5">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            <input
              v-model="profile.location"
              type="text"
              placeholder="所在城市"
              class="profile-input sm:col-span-2"
            />
            <input
              v-model="profile.height"
              type="text"
              placeholder="身高 cm"
              class="profile-input"
            />
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <input
              v-model="profile.education"
              type="text"
              placeholder="学校 / 专业"
              class="profile-input"
            />
            <input
              v-model="profile.job"
              type="text"
              placeholder="职业"
              class="profile-input"
            />
          </div>
          <input
            v-model="profile.bio"
            type="text"
            placeholder="一句话介绍你自己"
            class="profile-input w-full"
          />
        </div>
      </section>

      <!-- 兴趣森林 -->
      <section class="space-y-3">
        <div class="flex items-center justify-between">
          <h2 class="text-xs font-ink font-semibold text-ink tracking-wider">兴趣森林</h2>
          <span class="text-xs text-bamboo font-medium">
            已选 {{ selectedTags.length }} / {{ maxTags }}
          </span>
        </div>

        <div v-if="isLoadingTags" class="text-center py-8">
          <div class="inline-block w-6 h-6 border-2 border-ink/15 border-t-bamboo rounded-full animate-spin"></div>
          <p class="text-xs text-ink-soft mt-2">加载兴趣标签中…</p>
        </div>

        <div v-else class="space-y-4 max-h-[38vh] overflow-y-auto pr-1 tag-scroll-area border border-ink/10 rounded-xl p-3.5 bg-paper/70">
          <div v-for="group in hobbyGroups" :key="group.category">
            <h3 class="text-[11px] font-ink font-semibold text-ink-soft mb-2">
              {{ group.category }}
            </h3>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="tag in group.tags"
                :key="tag"
                type="button"
                @click="toggleTag(tag)"
                :class="[
                  'tag-pill transition-colors',
                  selectedTags.includes(tag) ? 'tag-selected' : 'tag-default'
                ]"
                :disabled="!selectedTags.includes(tag) && selectedTags.length >= maxTags"
              >
                {{ tag }}
              </button>
            </div>
          </div>
        </div>

        <p v-if="selectedTags.length < minTags" class="text-xs text-ink-soft text-center">
          请至少选择 {{ minTags }} 个兴趣标签
        </p>
      </section>

      <!-- 保存状态提示 -->
      <div v-if="saveError" role="alert" class="text-center text-xs text-rouge bg-rouge/10 border border-rouge/20 rounded-xl py-2 px-3">
        {{ saveError }}
      </div>

      <!-- 提交按钮 (Normal Flow — Zero Mobile Bottom Nav Collision) -->
      <div class="pt-1">
        <button
          type="button"
          @click="handleSubmit"
          :disabled="selectedTags.length < minTags || isSaving"
          :class="[
            'w-full py-3 rounded-xl text-sm font-ink tracking-widest transition-colors',
            selectedTags.length >= minTags && !isSaving
              ? 'bg-rouge text-white hover:bg-rouge/90 cursor-pointer'
              : 'bg-paper-muted text-ink-soft cursor-not-allowed'
          ]"
        >
          <span v-if="isSaving">正在保存档案…</span>
          <span v-else-if="selectedTags.length >= minTags">保存并开启灵魂解读</span>
          <span v-else>还需选择 {{ minTags - selectedTags.length }} 个标签</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

interface HobbyGroup {
  category: string
  tags: string[]
}

interface ProfileData {
  location: string
  height: string
  education: string
  job: string
  bio: string
}

const props = defineProps<{
  answers?: Record<number, string>
}>()

const emit = defineEmits<{
  (e: 'complete'): void
}>()

const minTags = 3
const maxTags = 10

const profile = ref<ProfileData>({
  location: '',
  height: '',
  education: '',
  job: '',
  bio: ''
})

const selectedTags = ref<string[]>([])
const hobbyGroups = ref<HobbyGroup[]>([])
const isLoadingTags = ref(true)
const isSaving = ref(false)
const saveError = ref('')

onMounted(async () => {
  try {
    const res = await fetch('/hobbies_zh.json')
    hobbyGroups.value = await res.json()
  } catch (err) {
    console.error('Failed to load hobby tags:', err)
    hobbyGroups.value = []
  } finally {
    isLoadingTags.value = false
  }
})

function toggleTag(tag: string) {
  const idx = selectedTags.value.indexOf(tag)
  if (idx !== -1) {
    selectedTags.value.splice(idx, 1)
  } else if (selectedTags.value.length < maxTags) {
    selectedTags.value.push(tag)
  }
}

async function handleSubmit() {
  if (selectedTags.value.length < minTags || isSaving.value) return

  isSaving.value = true
  saveError.value = ''

  try {
    // 将答案的 number key 转为 string key（JSON 序列化要求）
    const answersStr: Record<string, string> = {}
    if (props.answers) {
      for (const [k, v] of Object.entries(props.answers)) {
        answersStr[String(k)] = v
      }
    }

    await api.metaphysics.savePeachBlossomProfile({
      answers: answersStr,
      profile: { ...profile.value },
      tags: [...selectedTags.value]
    })

    console.log('桃花潭资料已保存到数据库')
    emit('complete')
  } catch (err: any) {
    console.error('保存桃花潭资料失败:', err)
    saveError.value = err.message || '保存失败，请重试'
  } finally {
    isSaving.value = false
  }
}
</script>

<style scoped>
.profile-input {
  width: 100%;
  padding: 0.65rem 0.85rem;
  border-radius: 10px;
  background: var(--bg-canvas, #f6f3ec);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  font-size: 0.8125rem;
  color: var(--text-primary, #1f2326);
  outline: none;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}
.profile-input::placeholder {
  color: var(--text-muted, #757c82);
}
.profile-input:focus {
  background: var(--bg-surface, #fcfbf8);
  border-color: var(--brand-celadon, #4f7267);
}
.tag-pill {
  padding: 0.35rem 0.75rem;
  border-radius: 8px;
  font-size: 0.75rem;
  cursor: pointer;
  white-space: nowrap;
}
.tag-default {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.12));
  color: var(--text-secondary, #4a5056);
}
.tag-default:hover:not(:disabled) {
  border-color: var(--brand-celadon, #4f7267);
  color: var(--text-primary, #1f2326);
}
.tag-default:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
.tag-selected {
  background: rgba(79, 114, 103, 0.14);
  border: 1px solid var(--brand-celadon, #4f7267);
  color: var(--brand-celadon, #4f7267);
  font-weight: 600;
}
</style>
