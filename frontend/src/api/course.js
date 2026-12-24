import request from './request'

export const getCourseList = (params) => {
  return request.get('/course', { params })
}

export const createCourse = (data) => {
  return request.post('/course', data)
}

export const updateCourse = (id, data) => {
  return request.put(`/course/${id}`, data)
}

export const deleteCourse = (id) => {
  return request.delete(`/course/${id}`)
}
