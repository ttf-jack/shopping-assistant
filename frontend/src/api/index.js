import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export const chatAPI = {
  sendMessage: (data) => api.post('/chat/', data),
  getWelcome: () => api.get('/welcome/'),
  getProducts: () => api.get('/products/'),
  compareProducts: (product1Id, product2Id) => api.post('/compare/', { product1_id: product1Id, product2_id: product2Id }),
  sendFeedback: (data) => api.post('/feedback/', data),
  getProfile: (userId) => api.get('/profile/', { params: { user_id: userId } }),
  getDialogueHistory: (userId) => api.get('/dialogue-history/', { params: { user_id: userId } })
}

export default api
