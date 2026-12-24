<template>
  <div class="schedule-page">
    <el-card shadow="never" class="search-card">
      <el-form :inline="true" :model="queryForm" class="search-form" @submit.prevent>
        <el-form-item label="日期">
          <el-date-picker
            v-model="queryForm.class_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            clearable
          />
        </el-form-item>
        <el-form-item label="课程">
          <el-select
            v-model="queryForm.course_id"
            placeholder="选择课程"
            clearable
            style="width: 180px"
          >
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="course.name"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="节次">
          <el-input
            v-model="queryForm.period"
            placeholder="如：1-2节"
            clearable
            style="width: 140px"
          />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="queryForm.keywords"
            :placeholder="isAdmin ? '学生姓名 / 课程名 / 地点' : '课程名 / 地点'"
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
        <el-button
          v-if="isAdmin"
          type="primary"
          :icon="Plus"
          @click="handleAdd"
        >
          新增课表
        </el-button>
      </div>
    </el-card>

    <el-card shadow="never" class="table-card">
      <el-table
        v-loading="loading"
        :data="scheduleList"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column type="index" label="序号" width="70" align="center" />
        <el-table-column prop="class_date" label="上课日期" width="120" />
        <el-table-column prop="period" label="节次" width="100" />
        <el-table-column prop="course_name" label="课程名称" min-width="160" />
        <el-table-column prop="user_name" label="学生" min-width="120" />
        <el-table-column prop="location" label="上课地点" min-width="160" />
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="isAdmin"
              type="primary"
              size="small"
              text
              :icon="Edit"
              @click="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              v-if="isAdmin"
              type="danger"
              size="small"
              text
              :icon="Delete"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryForm.page"
          v-model:page-size="queryForm.size"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchScheduleList"
          @current-change="fetchScheduleList"
        />
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑课表' : '新增课表'"
      width="520px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="scheduleForm"
        :rules="scheduleRules"
        label-width="90px"
      >
        <el-form-item label="学生ID" prop="user_id">
          <el-input-number v-model="scheduleForm.user_id" :min="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="上课日期" prop="class_date">
          <el-date-picker
            v-model="scheduleForm.class_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="节次" prop="period">
          <el-input v-model="scheduleForm.period" placeholder="如：1-2节" />
        </el-form-item>
        <el-form-item label="课程" prop="course_id">
          <el-select
            v-model="scheduleForm.course_id"
            placeholder="选择课程"
            style="width: 100%"
          >
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="course.name"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="上课地点" prop="location">
          <el-input v-model="scheduleForm.location" placeholder="请输入上课地点" />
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
import { reactive, ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  RefreshRight,
  Plus,
  Edit,
  Delete
} from '@element-plus/icons-vue'
import {
  getScheduleList,
  createSchedule,
  updateSchedule,
  deleteSchedule
} from '@/api/schedule.js'
import { getCourseList } from '@/api/course.js'

const user = JSON.parse(localStorage.getItem('user') || '{}')
const isAdmin = computed(() => user.role === 'admin')

const loading = ref(false)
const scheduleList = ref([])
const total = ref(0)
const courseOptions = ref([])

const queryForm = reactive({
  class_date: '',
  course_id: undefined,
  period: '',
  keywords: '',
  page: 1,
  size: 10
})

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const submitLoading = ref(false)
const formRef = ref(null)

const scheduleForm = reactive({
  user_id: undefined,
  class_date: '',
  period: '',
  course_id: undefined,
  location: ''
})

const scheduleRules = {
  user_id: [{ required: true, message: '请输入学生ID', trigger: 'change' }],
  class_date: [{ required: true, message: '请选择上课日期', trigger: 'change' }],
  period: [{ required: true, message: '请输入节次', trigger: 'blur' }],
  course_id: [{ required: true, message: '请选择课程', trigger: 'change' }]
}

onMounted(() => {
  fetchScheduleList()
  fetchCourseOptions()
})

const fetchScheduleList = async () => {
  loading.value = true
  try {
    const params = { ...queryForm }
    if (!params.class_date) delete params.class_date
    if (!params.course_id) delete params.course_id
    if (!params.period) delete params.period
    if (!params.keywords) delete params.keywords

    const res = await getScheduleList(params)
    const data = res || {}
    scheduleList.value = data.items || []
    total.value = data.total || 0
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const fetchCourseOptions = async () => {
  try {
    const res = await getCourseList({ page: 1, size: 100 })
    const data = res || {}
    courseOptions.value = data.items || []
  } catch (error) {
    console.error(error)
  }
}

const handleSearch = () => {
  queryForm.page = 1
  fetchScheduleList()
}

const handleReset = () => {
  queryForm.class_date = ''
  queryForm.course_id = undefined
  queryForm.period = ''
  queryForm.keywords = ''
  queryForm.page = 1
  queryForm.size = 10
  fetchScheduleList()
}

const resetForm = () => {
  scheduleForm.user_id = undefined
  scheduleForm.class_date = ''
  scheduleForm.period = ''
  scheduleForm.course_id = undefined
  scheduleForm.location = ''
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
  scheduleForm.user_id = row.user_id
  scheduleForm.class_date = row.class_date
  scheduleForm.period = row.period
  scheduleForm.course_id = row.course_id
  scheduleForm.location = row.location || ''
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
      await updateSchedule(editingId.value, scheduleForm)
      ElMessage.success('编辑成功')
    } else {
      await createSchedule(scheduleForm)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchScheduleList()
  } catch (error) {
    console.error(error)
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除该课表安排吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
    .then(async () => {
      await deleteSchedule(row.id)
      ElMessage.success('删除成功')
      fetchScheduleList()
    })
    .catch(() => {})
}
</script>

<style scoped>
.schedule-page {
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

.table-card {
  border-radius: 12px;
}

.pagination-wrapper {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}
</style>
