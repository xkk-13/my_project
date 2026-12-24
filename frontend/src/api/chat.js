import request from './request'

/**
 * 课程智能问答
 * @param {Object} data
 * @param {string} data.question 用户问题（1-2000字）
 * @param {Array<{role: 'user'|'assistant', content: string}>} data.history 历史消息，最多20条
 */
export const sendChatMessage = (data) => {
  // Agent 需要调用大模型和工具，耗时较长，单独放宽超时时间
  return request.post('/chat', data, { timeout: 60000 })
}