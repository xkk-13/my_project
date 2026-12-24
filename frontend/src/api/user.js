import request from './request'

export const getUserInfo = () => {
  return request.get('/user/info')
}

export const updateUserInfo = (data) => {
  return request.put('/user/info', data)
}

export const changePassword = (data) => {
  return request.put('/user/password', data)
}

export const getUserList = (params) => {
  return request.get('/user/admin/list', { params })
}

export const updateUser = (id, data) => {
  return request.put(`/user/admin/${id}`, data)
}

export const resetUserPassword = (id) => {
  return request.put(`/user/admin/${id}/reset-password`)
}
