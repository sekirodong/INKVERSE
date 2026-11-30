# 组件文档

本文档详细说明了 AstrBotUI Vue 应用中的核心组件。

## 目录

- [Captcha 组件](#captcha-组件)
- [LoginView 组件](#loginview-组件)
- [RegisterView 组件](#registerview-组件)
- [Toast 组件](#toast-组件)
- [SkeletonLoader 组件](#skeletonloader-组件)

---

## Captcha 组件

图形验证码组件，用于防止机器人攻击。

### 功能特性

- 自动生成 4 位随机验证码（字母和数字）
- Canvas 绘制，包含干扰线和噪点
- 点击刷新验证码
- 大小写不敏感验证
- 中国风样式设计

### Props

无

### Events

| 事件名 | 参数 | 说明 |
|--------|------|------|
| `code-change` | `code: string` | 验证码改变时触发，传递新的验证码 |

### Exposed Methods

通过 `ref` 访问的方法：

| 方法名 | 参数 | 返回值 | 说明 |
|--------|------|--------|------|
| `refresh()` | 无 | `void` | 刷新验证码，生成新的验证码 |
| `validate(input: string)` | `input: string` | `boolean` | 验证用户输入是否正确（不区分大小写） |

### 使用示例

```vue
<script setup lang="ts">
import { ref } from 'vue'
import Captcha from '@/components/Captcha.vue'

const captchaRef = ref<any>(null)
const currentCaptchaCode = ref('')
const userInput = ref('')

const handleSubmit = () => {
  // 方法 1: 使用 exposed 方法验证
  if (captchaRef.value?.validate(userInput.value)) {
    console.log('验证码正确')
  } else {
    console.log('验证码错误')
    captchaRef.value?.refresh() // 刷新验证码
  }
  
  // 方法 2: 使用 code-change 事件获取的验证码
  if (userInput.value.toUpperCase() === currentCaptchaCode.value) {
    console.log('验证码正确')
  }
}
</script>

<template>
  <div>
    <Captcha 
      ref="captchaRef"
      @code-change="(code) => currentCaptchaCode = code" 
    />
    
    <input 
      v-model="userInput"
      type="text" 
      placeholder="输入验证码"
      maxlength="4"
    />
    
    <button @click="handleSubmit">提交</button>
  </div>
</template>
```

### 样式定制

组件使用 Tailwind CSS 类，可以通过以下方式定制：

```vue
<Captcha class="custom-class" />
```

默认样式：
- Canvas 尺寸: 120x44px
- 圆角: `rounded-xl`
- 边框: `border-gray-200`
- 阴影: `shadow-sm ink-edge`

### 验证码字符集

```typescript
const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
// 排除了容易混淆的字符: I, O, 0, 1, L
```

### 技术细节

- 使用 Canvas API 绘制
- 字体: `bold 28px "Noto Serif SC"`
- 字符旋转角度: ±0.4 弧度
- 干扰线: 5 条随机线
- 噪点: 30 个随机点

---

## LoginView 组件

用户登录页面组件。

### 功能特性

- 邮箱和密码登录
- 图形验证码验证
- 密码显示/隐藏切换
- 表单验证
- 错误提示
- 加载状态
- 防重复提交
- 自动跳转

### Props

无

### Events

无（使用 Vue Router 进行导航）

### 表单字段

| 字段 | 类型 | 验证规则 | 说明 |
|------|------|----------|------|
| `email` | `string` | 必填，邮箱格式 | 用户邮箱地址 |
| `password` | `string` | 必填 | 用户密码 |
| `captchaInput` | `string` | 必填，4位字符 | 图形验证码 |

### 使用示例

```vue
<script setup lang="ts">
import { useRouter } from 'vue-router'
import LoginView from '@/views/LoginView.vue'

const router = useRouter()

// 在路由配置中使用
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { requiresAuth: false }
  }
]
</script>
```

### 登录流程

1. 用户输入邮箱、密码、验证码
2. 点击"开启灵界之旅"按钮
3. 前端验证表单（邮箱格式、密码非空、验证码正确）
4. 调用 `authStore.login()` 发送登录请求
5. 登录成功：
   - 显示成功提示
   - 保存会话状态
   - 根据屏幕尺寸跳转到移动端或桌面端主界面
6. 登录失败：
   - 显示错误提示
   - 刷新验证码
   - 清空验证码输入

### 错误处理

| 错误类型 | 提示信息 |
|----------|----------|
| 邮箱为空 | "请输入飞鸽传书地址（邮箱）" |
| 邮箱格式错误 | "请输入有效的飞鸽传书地址（邮箱）" |
| 密码为空 | "请输入您的密钥（密码）" |
| 验证码为空 | "请输入灵纹验证码" |
| 验证码错误 | "灵纹（验证码）校验失败，请重试" |
| 登录失败 | 根据后端返回的错误信息显示 |

### 样式特性

- 中国风设计
- 背景渐变光晕效果
- 输入框焦点动画
- 按钮悬停动画
- 错误提示震动动画
- 响应式布局

### 依赖

- `vue-router` - 路由导航
- `lucide-vue-next` - 图标
- `@/stores/auth` - 认证状态管理
- `@/composables/useToast` - 提示消息
- `@/composables/useRequestDeduplication` - 请求去重
- `@/utils/errorHandler` - 错误处理

---

## RegisterView 组件

用户注册页面组件。

### 功能特性

- 用户名、邮箱、密码注册
- 邮箱验证码验证
- 图形验证码验证
- 密码显示/隐藏切换
- 密码确认
- 表单验证
- 60秒倒计时
- 错误提示
- 加载状态
- 防重复提交
- 自动跳转

### Props

无

### Events

无（使用 Vue Router 进行导航）

### 表单字段

| 字段 | 类型 | 验证规则 | 说明 |
|------|------|----------|------|
| `username` | `string` | 必填 | 用户名 |
| `email` | `string` | 必填，邮箱格式 | 用户邮箱地址 |
| `emailCode` | `string` | 必填 | 邮箱验证码 |
| `password` | `string` | 必填，≥6位 | 用户密码 |
| `confirmPassword` | `string` | 必填，与密码一致 | 确认密码 |
| `captchaInput` | `string` | 必填，4位字符 | 图形验证码 |

### 使用示例

```vue
<script setup lang="ts">
import { useRouter } from 'vue-router'
import RegisterView from '@/views/RegisterView.vue'

const router = useRouter()

// 在路由配置中使用
const routes = [
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
    meta: { requiresAuth: false }
  }
]
</script>
```

### 注册流程

1. 用户输入用户名、邮箱
2. 点击"发送验证"按钮，接收邮箱验证码
3. 输入邮箱验证码、密码、确认密码、图形验证码
4. 点击"确认结缘"按钮
5. 前端验证表单（所有字段验证）
6. 调用 `authStore.register()` 发送注册请求
7. 注册成功：
   - 显示成功提示
   - 自动登录
   - 根据屏幕尺寸跳转到移动端或桌面端主界面
8. 注册失败：
   - 显示错误提示
   - 刷新验证码
   - 清空验证码输入

### 邮箱验证码功能

```typescript
// 发送验证码
const handleSendEmailCode = async () => {
  // 验证邮箱格式
  if (!validateEmail(email)) {
    showError('请输入有效的邮箱地址')
    return
  }
  
  // 调用 API 发送验证码
  await authApi.sendEmailCode({
    email: email,
    purpose: 'register'
  })
  
  // 开始 60 秒倒计时
  startCountdown()
}
```

倒计时特性：
- 发送验证码后，按钮显示"60s 后重试"
- 每秒递减，倒计时结束后恢复"发送验证"
- 倒计时期间按钮禁用

### 错误处理

| 错误类型 | 提示信息 |
|----------|----------|
| 用户名为空 | "请输入您的雅号（用户名）" |
| 邮箱为空 | "请输入飞鸽传书地址（邮箱）" |
| 邮箱格式错误 | "请输入有效的飞鸽传书地址（邮箱）" |
| 邮箱验证码为空 | "请输入邮箱验证码" |
| 密码为空 | "请设定您的密钥（密码）" |
| 密码长度不足 | "密钥长度需大于6位" |
| 密码不一致 | "两次输入的密钥不一致" |
| 验证码为空 | "请输入灵纹验证码" |
| 验证码错误 | "灵纹（验证码）校验失败，请重试" |
| 注册失败 | 根据后端返回的错误信息显示 |

### 样式特性

- 中国风设计
- 背景渐变光晕效果
- 输入框焦点动画
- 按钮悬停动画
- 倒计时按钮脉冲动画
- 错误提示震动动画
- 响应式布局

### 依赖

- `vue-router` - 路由导航
- `lucide-vue-next` - 图标
- `@/stores/auth` - 认证状态管理
- `@/composables/useToast` - 提示消息
- `@/composables/useRequestDeduplication` - 请求去重
- `@/utils/errorHandler` - 错误处理

---

## Toast 组件

全局提示消息组件。

### 功能特性

- 成功、错误、警告、信息四种类型
- 自动消失（可配置时长）
- 进度条动画
- 滑入滑出动画
- 支持多个提示同时显示

### Props

| 属性 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `message` | `string` | 必填 | 提示消息内容 |
| `type` | `'success' \| 'error' \| 'warning' \| 'info'` | `'info'` | 提示类型 |
| `duration` | `number` | `3000` | 显示时长（毫秒），0 表示不自动消失 |

### Events

| 事件名 | 参数 | 说明 |
|--------|------|------|
| `close` | 无 | 提示关闭时触发 |

### 使用示例

#### 方式 1: 使用 useToast composable（推荐）

```vue
<script setup lang="ts">
import { useToast } from '@/composables/useToast'

const { showSuccess, showError, showWarning, showInfo } = useToast()

const handleSuccess = () => {
  showSuccess('操作成功！')
}

const handleError = () => {
  showError('操作失败，请重试')
}

const handleWarning = () => {
  showWarning('请注意检查输入')
}

const handleInfo = () => {
  showInfo('这是一条提示信息', 5000) // 5秒后消失
}
</script>

<template>
  <div>
    <button @click="handleSuccess">成功提示</button>
    <button @click="handleError">错误提示</button>
    <button @click="handleWarning">警告提示</button>
    <button @click="handleInfo">信息提示</button>
  </div>
</template>
```

#### 方式 2: 直接使用组件

```vue
<script setup lang="ts">
import { ref } from 'vue'
import Toast from '@/components/Toast.vue'

const showToast = ref(false)

const handleClick = () => {
  showToast.value = true
}
</script>

<template>
  <div>
    <button @click="handleClick">显示提示</button>
    
    <Toast
      v-if="showToast"
      message="这是一条提示消息"
      type="success"
      :duration="3000"
      @close="showToast = false"
    />
  </div>
</template>
```

### 提示类型样式

| 类型 | 背景色 | 图标 | 用途 |
|------|--------|------|------|
| `success` | 绿色 | ✓ | 操作成功 |
| `error` | 红色 | ✗ | 操作失败 |
| `warning` | 黄色 | ⚠ | 警告信息 |
| `info` | 蓝色 | ℹ | 一般信息 |

### ToastContainer 组件

用于在应用根组件中显示所有提示消息。

```vue
<!-- App.vue -->
<script setup lang="ts">
import ToastContainer from '@/components/ToastContainer.vue'
</script>

<template>
  <div id="app">
    <router-view />
    <ToastContainer />
  </div>
</template>
```

---

## SkeletonLoader 组件

骨架屏加载组件，用于在内容加载时显示占位符。

### 功能特性

- 多种预设类型（文本、卡片、列表等）
- 自定义尺寸
- 脉冲动画效果
- 响应式设计

### Props

| 属性 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `type` | `'text' \| 'card' \| 'list' \| 'avatar' \| 'custom'` | `'text'` | 骨架屏类型 |
| `count` | `number` | `1` | 重复次数 |
| `height` | `string` | `'20px'` | 高度（仅 custom 类型） |
| `width` | `string` | `'100%'` | 宽度（仅 custom 类型） |

### 使用示例

```vue
<script setup lang="ts">
import { ref } from 'vue'
import SkeletonLoader from '@/components/SkeletonLoader.vue'

const loading = ref(true)
const data = ref(null)

const fetchData = async () => {
  loading.value = true
  try {
    data.value = await api.getData()
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div>
    <!-- 文本骨架屏 -->
    <SkeletonLoader v-if="loading" type="text" :count="3" />
    <div v-else>{{ data }}</div>
    
    <!-- 卡片骨架屏 -->
    <SkeletonLoader v-if="loading" type="card" />
    <div v-else class="card">...</div>
    
    <!-- 列表骨架屏 -->
    <SkeletonLoader v-if="loading" type="list" :count="5" />
    <ul v-else>...</ul>
    
    <!-- 自定义骨架屏 -->
    <SkeletonLoader 
      v-if="loading" 
      type="custom" 
      height="200px" 
      width="100%" 
    />
  </div>
</template>
```

### 骨架屏类型

| 类型 | 说明 | 适用场景 |
|------|------|----------|
| `text` | 文本行 | 段落、标题 |
| `card` | 卡片 | 内容卡片 |
| `list` | 列表项 | 列表 |
| `avatar` | 头像 | 用户头像 |
| `custom` | 自定义 | 特殊尺寸 |

---

## 组件开发规范

### 命名规范

- 组件文件名使用 PascalCase: `MyComponent.vue`
- 组件名使用 PascalCase: `<MyComponent />`
- Props 使用 camelCase: `myProp`
- Events 使用 kebab-case: `@my-event`

### 类型定义

```typescript
// 定义 Props
interface Props {
  title: string
  count?: number
}

const props = withDefaults(defineProps<Props>(), {
  count: 0
})

// 定义 Events
const emit = defineEmits<{
  click: [id: number]
  change: [value: string]
}>()
```

### 样式规范

- 使用 Tailwind CSS 工具类
- 使用 `.font-ink` 应用中国风字体
- 使用 `.ink-edge` 添加阴影效果
- 保持一致的圆角 (20px-40px)
- 使用主题颜色变量

### 测试规范

每个组件都应该有对应的测试文件：

```
components/
├── MyComponent.vue
└── MyComponent.test.ts
```

测试应该覆盖：
- 组件渲染
- Props 验证
- Events 触发
- 用户交互
- 边界情况

---

## 相关文档

- [API 文档](../services/README.md)
- [状态管理文档](../stores/README.md)
- [路由配置文档](../router/README.md)
- [测试指南](../tests/README.md)

---

**最后更新**: 2026-01-19
