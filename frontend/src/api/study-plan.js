import request from './request'

export const getStudyPlanList = (params) => {
  return request.get('/study-plan', { params })
}

export const getStudyPlanDetail = (id) => {
  return request.get(`/study-plan/${id}`)
}

export const createStudyPlan = (data) => {
  return request.post('/study-plan', data)
}

export const updateStudyPlan = (id, data) => {
  return request.put(`/study-plan/${id}`, data)
}

export const deleteStudyPlan = (id) => {
  return request.delete(`/study-plan/${id}`)
}
