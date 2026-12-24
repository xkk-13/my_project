<template>
  <div class="dashboard-page">
    <el-row :gutter="20">
      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card shadow="hover" class="stat-card blue">
          <div class="stat-icon">
            <el-icon size="32"><Reading /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_courses }}</div>
            <div class="stat-label">课程总数</div>
          </div>
        </el-card>
      </el-col>

      <el-col v-if="isAdmin" :xs="24" :sm="12" :md="8" :lg="6">
        <el-card shadow="hover" class="stat-card purple">
          <div class="stat-icon">
            <el-icon size="32"><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_users }}</div>
            <div class="stat-label">用户总数</div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card shadow="hover" class="stat-card green">
          <div class="stat-icon">
            <el-icon size="32"><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.today_schedule }}</div>
            <div class="stat-label">今日课表</div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12" :md="8" :lg="6">
        <el-card shadow="hover" class="stat-card orange">
          <div class="stat-icon">
            <el-icon size="32"><List /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pending_study_plans }}</div>
            <div class="stat-label">待办计划</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" class="welcome-card">
      <div class="welcome-content">
        <div class="welcome-text">
          <h2>👋 你好，{{ userName }}！</h2>
          <p>欢迎使用校园课程助手，开始高效管理你的课程与学习计划吧。</p>
        </div>
        <div class="welcome-actions">
          <el-button type="primary" @click="goToSchedule">查看今日课表</el-button>
          <el-button @click="goToStudyPlan">查看学习计划</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Reading, User, Calendar, List } from '@element-plus/icons-vue'
import { getDashboardStats } from '@/api/dashboard.js'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('user') || '{}')
const userName = user.name || user.username || '同学'
const isAdmin = computed(() => user.role === 'admin')

const stats = ref({
  total_courses: 0,
  total_users: 0,
  total_study_plans: 0,
  pending_study_plans: 0,
  today_schedule: 0,
  is_admin: false
})

onMounted(() => {
  fetchStats()
})

const fetchStats = async () => {
  try {
    const res = await getDashboardStats()
    stats.value = res || {}
  } catch (error) {
    console.error(error)
  }
}

const goToSchedule = () => {
  router.push('/schedule')
}

const goToStudyPlan = () => {
  router.push('/study-plan')
}
</script>

<style scoped>
.dashboard-page {
  min-height: 100%;
}

.stat-card {
  border-radius: 16px;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  color: #fff;
  border: none;
}

.stat-card.blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-card.purple {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-card.green {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-card.orange {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
  margin-top: 4px;
}

.welcome-card {
  border-radius: 16px;
  margin-top: 8px;
}

.welcome-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 20px;
}

.welcome-text h2 {
  margin: 0 0 8px;
  font-size: 22px;
  color: #333;
}

.welcome-text p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.welcome-actions {
  display: flex;
  gap: 12px;
}
</style>
