import request from './request'

export const getScheduleList = (params) => {
  return request.get('/schedule', { params })
}

export const getScheduleDetail = (id) => {
  return request.get(`/schedule/${id}`)
}

export const createSchedule = (data) => {
  return request.post('/schedule', data)
}

export const updateSchedule = (id, data) => {
  return request.put(`/schedule/${id}`, data)
}

export const deleteSchedule = (id) => {
  return request.delete(`/schedule/${id}`)
}
