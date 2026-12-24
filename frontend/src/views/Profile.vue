<template>
  <div class="profile-page">
    <el-row :gutter="20">
      <el-col :xs="24" :md="8">
        <el-card shadow="never" class="profile-card">
          <div class="profile-avatar">
            <div class="avatar-circle">
              <el-icon size="48" color="#667eea"><User /></el-icon>
            </div>
            <h3>{{ userInfo.name || userInfo.username }}</h3>
            <p class="role-tag">
              <el-tag :type="isAdmin ? 'danger' : 'primary'">
                {{ isAdmin ? '管理员' : '学生' }}
              </el-tag>
            </p>
          </div>
          <div class="profile-meta">
            <div class="meta-row">
              <span class="meta-label">账号</span>
              <span class="meta-value">{{ userInfo.username }}</span>
            </div>
            <div class="meta-row">
              <span class="meta-label">邮箱</span>
              <span class="meta-value">{{ userInfo.email || '-' }}</span>
            </div>
            <div class="meta-row">
              <span class="meta-label">手机号</span>
              <span class="meta-value">{{ userInfo.phone || '-' }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="16">
        <el-card shadow="never" class="form-card">
          <template #header>
            <div class="card-header">编辑资料</div>
          </template>
          <el-form
            ref="profileFormRef"
            :model="profileForm"
            :rules="profileRules"
            label-width="80px"
          >
            <el-form-item label="昵称" prop="name">
              <el-input v-model="profileForm.name" placeholder="请输入昵称" />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
            </el-form-item>
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="profileForm.phone" placeholder="请输入手机号" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="submitLoading" @click="handleUpdateProfile">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card shadow="never" class="form-card password-card">
          <template #header>
            <div class="card-header">修改密码</div>
          </template>
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="100px"
          >
            <el-form-item label="原密码" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                show-password
                placeholder="请输入原密码"
              />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                show-password
                placeholder="请输入新密码（至少6位）"
              />
            </el-form-item>
            <el-form-item label="确认新密码" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                show-password
                placeholder="请再次输入新密码"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="pwdLoading" @click="handleChangePassword">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { User } from '@element-plus/icons-vue'
import { getUserInfo, updateUserInfo, changePassword } from '@/api/user.js'

const user = JSON.parse(localStorage.getItem('user') || '{}')
const isAdmin = computed(() => user.role === 'admin')

const userInfo = ref({ ...user })
const profileFormRef = ref(null)
const passwordFormRef = ref(null)
const submitLoading = ref(false)
const pwdLoading = ref(false)

const profileForm = reactive({
  name: '',
  email: '',
  phone: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const profileRules = {
  name: [{ required: true, message: '请输入昵称', trigger: 'blur' }]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入新密码'))
  } else if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 位', trigger: 'blur' }
  ],
  confirm_password: [{ validator: validateConfirmPassword, trigger: 'blur' }]
}

onMounted(() => {
  fetchUserInfo()
})

const fetchUserInfo = async () => {
  try {
    const res = await getUserInfo()
    userInfo.value = res
    profileForm.name = res.name || ''
    profileForm.email = res.email || ''
    profileForm.phone = res.phone || ''
  } catch (error) {
    console.error(error)
  }
}

const handleUpdateProfile = async () => {
  try {
    await profileFormRef.value.validate()
  } catch {
    return
  }

  submitLoading.value = true
  try {
    await updateUserInfo(profileForm)
    ElMessage.success('保存成功')
    const res = await getUserInfo()
    localStorage.setItem('user', JSON.stringify(res))
    userInfo.value = res
  } catch (error) {
    console.error(error)
  } finally {
    submitLoading.value = false
  }
}

const handleChangePassword = async () => {
  try {
    await passwordFormRef.value.validate()
  } catch {
    return
  }

  pwdLoading.value = true
  try {
    await changePassword({
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })
    ElMessage.success('密码修改成功')
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
  } catch (error) {
    console.error(error)
  } finally {
    pwdLoading.value = false
  }
}
</script>

<style scoped>
.profile-page {
  min-height: 100%;
}

.profile-card {
  border-radius: 16px;
  text-align: center;
  padding: 24px;
}

.profile-avatar {
  margin-bottom: 24px;
}

.avatar-circle {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
}

.profile-avatar h3 {
  margin: 0 0 8px;
  font-size: 20px;
  color: #333;
}

.role-tag {
  margin: 0;
}

.profile-meta {
  text-align: left;
}

.meta-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.meta-row:last-child {
  border-bottom: none;
}

.meta-label {
  color: #999;
  font-size: 14px;
}

.meta-value {
  color: #333;
  font-size: 14px;
  font-weight: 500;
}

.form-card {
  border-radius: 16px;
  margin-bottom: 20px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.password-card {
  margin-top: 20px;
}
</style>
