<template>
  <div class="study-plan-page">
    <el-card shadow="never" class="search-card">
      <el-form :inline="true" :model="queryForm" class="search-form" @submit.prevent>
        <el-form-item label="状态">
          <el-select
            v-model="queryForm.status"
            placeholder="全部状态"
            clearable
            style="width: 140px"
          >
            <el-option label="进行中" :value="0" />
            <el-option label="已完成" :value="1" />
            <el-option label="已放弃" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="queryForm.keywords"
            placeholder="标题 / 内容"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
          <el-button :icon="RefreshRight" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <div class="action-bar">
        <el-button type="primary" :icon="Plus" @click="handleAdd">
          新增计划
        </el-button>
      </div>
    </el-card>

    <div v-loading="loading" class="plan-grid">
      <el-card
        v-for="plan in planList"
        :key="plan.id"
        shadow="hover"
        class="plan-card"
      >
        <div class="plan-header">
          <h3 class="plan-title">{{ plan.title }}</h3>
          <el-tag :type="statusType(plan.status)" size="small">
            {{ statusText(plan.status) }}
          </el-tag>
        </div>

        <p class="plan-content">{{ plan.content }}</p>

        <div class="plan-meta">
          <div class="meta-item">
            <el-icon><Calendar /></el-icon>
            <span>截止：{{ plan.deadline || '暂无' }}</span>
          </div>
        </div>

        <div class="plan-actions">
          <el-button type="primary" size="small" text :icon="Edit" @click="handleEdit(plan)">
            编辑
          </el-button>
          <el-button type="danger" size="small" text :icon="Delete" @click="handleDelete(plan)">
            删除
          </el-button>
        </div>
      </el-card>
    </div>

    <div class="pagination-wrapper">
      <el-pagination
        v-model:current-page="queryForm.page"
        v-model:page-size="queryForm.size"
        :page-sizes="[8, 12, 24]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchPlanList"
        @current-change="fetchPlanList"
      />
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑学习计划' : '新增学习计划'"
      width="560px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="planForm"
        :rules="planRules"
        label-width="80px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="planForm.title" placeholder="请输入计划标题" />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="planForm.content"
            type="textarea"
            :rows="4"
            placeholder="请输入计划内容"
          />
        </el-form-item>
        <el-form-item label="截止日期" prop="deadline">
          <el-date-picker
            v-model="planForm.deadline"
            type="date"
            placeholder="选择截止日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="planForm.status">
            <el-radio :label="0">进行中</el-radio>
            <el-radio :label="1">已完成</el-radio>
            <el-radio :label="2">已放弃</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  RefreshRight,
  Plus,
  Edit,
  Delete,
  Calendar
} from '@element-plus/icons-vue'
import {
  getStudyPlanList,
  createStudyPlan,
  updateStudyPlan,
  deleteStudyPlan
} from '@/api/study-plan.js'

const loading = ref(false)
const planList = ref([])
const total = ref(0)

const queryForm = reactive({
  status: undefined,
  keywords: '',
  page: 1,
  size: 8
})

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)

const planForm = reactive({
  title: '',
  content: '',
  status: 0,
  deadline: ''
})

const planRules = {
  title: [{ required: true, message: '请输入计划标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入计划内容', trigger: 'blur' }]
}

onMounted(() => {
  fetchPlanList()
})

const fetchPlanList = async () => {
  loading.value = true
  try {
    const params = { ...queryForm }
    if (params.status === undefined || params.status === null || params.status === '') {
      delete params.status
    }
    if (!params.keywords) delete params.keywords

    const res = await getStudyPlanList(params)
    const data = res || {}
    planList.value = data.items || []
    total.value = data.total || 0
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const statusText = (status) => {
  const map = { 0: '进行中', 1: '已完成', 2: '已放弃' }
  return map[status] || '未知'
}

const statusType = (status) => {
  const map = { 0: 'primary', 1: 'success', 2: 'info' }
  return map[status] || 'info'
}

const handleSearch = () => {
  queryForm.page = 1
  fetchPlanList()
}

const handleReset = () => {
  queryForm.status = undefined
  queryForm.keywords = ''
  queryForm.page = 1
  queryForm.size = 8
  fetchPlanList()
}

const resetForm = () => {
  planForm.title = ''
  planForm.content = ''
  planForm.status = 0
  planForm.deadline = ''
  editingId.value = null
  isEdit.value = false
}

const handleAdd = () => {
  resetForm()
  isEdit.value = false
  dialogVisible.value = true
}

const handleEdit = (row) => {
  resetForm()
  isEdit.value = true
  editingId.value = row.id
  planForm.title = row.title
  planForm.content = row.content
  planForm.status = row.status
  planForm.deadline = row.deadline || ''
  dialogVisible.value = true
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateStudyPlan(editingId.value, planForm)
      ElMessage.success('编辑成功')
    } else {
      await createStudyPlan(planForm)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchPlanList()
  } catch (error) {
    console.error(error)
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除学习计划【${row.title}】吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
    .then(async () => {
      await deleteStudyPlan(row.id)
      ElMessage.success('删除成功')
      fetchPlanList()
    })
    .catch(() => {})
}
</script>

<style scoped>
.study-plan-page {
  min-height: 100%;
}

.search-card {
  margin-bottom: 20px;
  border-radius: 12px;
}

.search-form {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.action-bar {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}

.plan-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.plan-card {
  border-radius: 12px;
  transition: all 0.3s ease;
}

.plan-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.08);
}

.plan-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.plan-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.plan-content {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 66px;
}

.plan-meta {
  margin-bottom: 16px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #999;
}

.plan-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.pagination-wrapper {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}
</style>
