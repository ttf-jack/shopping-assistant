<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-content">
        <h1>🛒 智慧购物小助手</h1>
        <p class="subtitle">多Agent协作的智能导购系统</p>
      </div>
    </header>

    <main class="app-main">
      <div class="chat-container">
        <div class="welcome-section" v-if="messages.length === 0">
          <div class="welcome-icon">🎁</div>
          <h2>你好呀！我是你的智慧购物小助手</h2>
          <p>告诉我你想找什么，或者直接说送礼对象和预算，我可以帮你推荐好物！</p>
          <div class="quick-queries">
            <button @click="quickQuery('推荐送妈妈的生日礼物')" class="quick-btn">🎂 送妈妈生日礼物</button>
            <button @click="quickQuery('帮我找适合送闺蜜的礼物')" class="quick-btn">💝 送闺蜜礼物</button>
            <button @click="quickQuery('有什么实用的父亲节礼物推荐')" class="quick-btn">🎁 父亲节礼物</button>
            <button @click="quickQuery('200元以内送老师的礼物')" class="quick-btn">📚 送老师礼物</button>
          </div>
        </div>

        <div class="messages" v-else>
          <div
            v-for="(msg, index) in messages"
            :key="index"
            :class="['message', msg.role]"
          >
            <div class="message-content">
              <div class="message-text" v-html="formatMessage(msg.content)"></div>
            </div>
          </div>
          <div v-if="loading" class="message bot">
            <div class="message-content">
              <div class="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        </div>

        <div class="recommendations" v-if="recommendations.length > 0 && !loading">
          <h3>✨ 为你推荐</h3>
          <div class="product-grid">
            <div
              v-for="product in recommendations"
              :key="product.id"
              class="product-card"
              @click="selectProduct(product)"
            >
              <div class="product-image">{{ getProductEmoji(product.category) }}</div>
              <div class="product-info">
                <h4>{{ product.name }}</h4>
                <div class="product-meta">
                  <span class="price">¥{{ product.price }}</span>
                  <span class="rating">⭐ {{ product.rating }}</span>
                </div>
                <p class="product-reason">{{ product.recommendation_reason || '综合推荐' }}</p>
                <div class="product-tags">
                  <span v-for="tag in (product.tags || []).slice(0, 3)" :key="tag" class="tag">{{ tag }}</span>
                </div>
              </div>
              <div class="product-actions">
                <button class="action-btn compare" @click.stop="compareProduct(product)" title="对比">⚖️</button>
                <button class="action-btn dislike" @click.stop="dislikeProduct(product)" title="不喜欢">👎</button>
              </div>
            </div>
          </div>
          <div class="recommendation-actions">
            <button @click="changeBatch" class="action-btn-main">🔄 换一批</button>
            <button @click="refineSearch" class="action-btn-secondary">🔍 精细搜索</button>
          </div>
        </div>

        <div class="comparison-result" v-if="comparisonText">
          <h3>📊 商品对比</h3>
          <pre>{{ comparisonText }}</pre>
          <button @click="closeComparison" class="action-btn-secondary">关闭</button>
        </div>
      </div>

      <div class="input-container">
        <input
          v-model="userInput"
          @keyup.enter="sendMessage"
          placeholder="输入你想找的商品，比如：'推荐送妈妈的生日礼物'"
          class="input-field"
          :disabled="loading"
        />
        <button @click="sendMessage" class="send-btn" :disabled="loading || !userInput.trim()">
          {{ loading ? '...' : '发送' }}
        </button>
      </div>

      <div class="user-profile-panel" v-if="showProfile">
        <h3>👤 用户画像</h3>
        <div class="profile-info">
          <p><strong>价格敏感度：</strong>{{ userProfile.price_sensitivity === 'high' ? '价格敏感' : userProfile.price_sensitivity === 'low' ? '品质优先' : '中等' }}</p>
          <p><strong>偏好标签：</strong>{{ userProfile.preferences?.join(', ') || '暂无' }}</p>
          <p><strong>常买品类：</strong>{{ userProfile.categories?.join(', ') || '暂无' }}</p>
        </div>
        <button @click="showProfile = false" class="action-btn-secondary">关闭</button>
      </div>
    </main>
  </div>
</template>

<script>
import { chatAPI } from './api'

export default {
  name: 'App',
  data() {
    return {
      userInput: '',
      messages: [],
      recommendations: [],
      comparisonText: '',
      loading: false,
      userId: 'user_' + Date.now(),
      userProfile: {
        price_sensitivity: 'medium',
        preferences: [],
        categories: [],
        scenes: []
      },
      showProfile: false,
      dialogueState: 'init',
      intentTags: {}
    }
  },
  async mounted() {
    try {
      const res = await chatAPI.getWelcome()
      if (res.data?.welcome_message) {
        this.messages.push({
          role: 'bot',
          content: res.data.welcome_message
        })
      }
    } catch (e) {
      this.messages.push({
        role: 'bot',
        content: '你好呀！我是你的智慧购物小助手~\n\n告诉我你想找什么，我可以帮你推荐好物！🎁'
      })
    }
  },
  methods: {
    formatMessage(text) {
      if (!text) return ''
      return text.replace(/\n/g, '<br>')
    },
    getProductEmoji(category) {
      const emojiMap = {
        '家居': '🏠',
        '美妆': '💄',
        '数码': '📱',
        '食品': '🍪',
        '茶叶': '🍵',
        '个护': '🧴',
        '饰品': '💍',
        '文具': '📝',
        '家电': '🏡',
        '服饰': '👕'
      }
      return emojiMap[category] || '📦'
    },
    quickQuery(query) {
      this.userInput = query
      this.sendMessage()
    },
    async sendMessage() {
      if (!this.userInput.trim() || this.loading) return

      const input = this.userInput.trim()
      this.messages.push({
        role: 'user',
        content: input
      })
      this.userInput = ''
      this.loading = true
      this.recommendations = []
      this.comparisonText = ''

      try {
        const res = await chatAPI.sendMessage({
          user_input: input,
          user_id: this.userId,
          feedback: '',
          context: {
            user_profile: this.userProfile
          }
        })

        if (res.data) {
          const { dialogue_response, recommendations, intent_tags, needs_clarification, clarification_questions } = res.data

          if (dialogue_response) {
            this.messages.push({
              role: 'bot',
              content: dialogue_response
            })
          }

          if (needs_clarification && clarification_questions?.length > 0) {
            const questionText = clarification_questions.join('\n')
            this.messages.push({
              role: 'bot',
              content: questionText
            })
          }

          if (recommendations?.length > 0) {
            this.recommendations = recommendations.map(r => ({
              ...r,
              recommendation_reason: r.recommendation_reason
            }))
          }

          if (intent_tags) {
            this.intentTags = intent_tags
          }

          this.dialogueState = res.data.dialogue_state || 'showing_recommendations'
        }
      } catch (e) {
        console.error(e)
        this.messages.push({
          role: 'bot',
          content: '抱歉，出了点小问题，请再试一次~ 😅'
        })
      } finally {
        this.loading = false
      }
    },
    selectProduct(product) {
      this.messages.push({
        role: 'user',
        content: `我想看看这个：${product.name}`
      })
      this.messages.push({
        role: 'bot',
        content: `好的！让我给你详细介绍一下这款商品~\n\n✨ ${product.name}\n💰 价格：¥${product.price}\n⭐ 评分：${product.rating} | 📦 销量：${product.sales}\n\n🏷️ ${(product.tags || []).join(' | ')}\n\n${product.recommendation_reason || '这是一款很不错的选择！'}`
      })
    },
    async compareProduct(product) {
      const firstProduct = this.recommendations[0]
      if (!firstProduct) return

      this.messages.push({
        role: 'user',
        content: `帮我对比一下 ${product.name} 和 ${firstProduct.name}`
      })

      try {
        const res = await chatAPI.compareProducts(firstProduct.id, product.id)
        if (res.data?.comparison_text) {
          this.comparisonText = res.data.comparison_text
          this.messages.push({
            role: 'bot',
            content: '📊 这是这两个商品的对比分析：'
          })
        }
      } catch (e) {
        console.error(e)
        this.messages.push({
          role: 'bot',
          content: '抱歉，对比功能暂时出了点问题~ 😅'
        })
      }
    },
    async dislikeProduct(product) {
      this.messages.push({
        role: 'user',
        content: `不太喜欢 ${product.name}，帮我换一个`
      })
      this.loading = true
      this.recommendations = []

      try {
        const res = await chatAPI.sendMessage({
          user_input: '换一批推荐',
          user_id: this.userId,
          feedback: 'dont_like',
          context: {
            user_profile: this.userProfile,
            excluded_product_id: product.id
          }
        })

        if (res.data?.recommendations?.length > 0) {
          this.recommendations = res.data.recommendations
          this.messages.push({
            role: 'bot',
            content: '好的，为你换一批推荐~ 🔄'
          })
        }
      } catch (e) {
        console.error(e)
      } finally {
        this.loading = false
      }
    },
    async changeBatch() {
      this.loading = true
      this.messages.push({
        role: 'user',
        content: '换一批推荐'
      })

      try {
        const res = await chatAPI.sendMessage({
          user_input: '换一批推荐',
          user_id: this.userId,
          feedback: 'change_batch',
          context: {
            user_profile: this.userProfile
          }
        })

        if (res.data?.recommendations?.length > 0) {
          this.recommendations = res.data.recommendations
          this.messages.push({
            role: 'bot',
            content: '好的，为你换一批推荐~ 🔄'
          })
        }
      } catch (e) {
        console.error(e)
      } finally {
        this.loading = false
      }
    },
    refineSearch() {
      this.messages.push({
        role: 'bot',
        content: '请告诉我你更具体的需求，比如：\n• 预算范围\n• 想要的风格\n• 特殊要求'
      })
    },
    closeComparison() {
      this.comparisonText = ''
    }
  }
}
</script>

<style>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  text-align: center;
}

.app-header h1 {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-size: 1.8rem;
  margin-bottom: 0.25rem;
}

.subtitle {
  color: #666;
  font-size: 0.9rem;
}

.app-main {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  padding: 2rem;
  display: flex;
  flex-direction: column;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.welcome-section {
  text-align: center;
  padding: 3rem 2rem;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.welcome-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.welcome-section h2 {
  color: #333;
  margin-bottom: 0.5rem;
}

.welcome-section p {
  color: #666;
  margin-bottom: 2rem;
}

.quick-queries {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  justify-content: center;
}

.quick-btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 25px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.quick-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
}

.messages {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.message {
  display: flex;
  max-width: 80%;
}

.message.user {
  align-self: flex-end;
}

.message.bot {
  align-self: flex-start;
}

.message-content {
  padding: 1rem 1.5rem;
  border-radius: 18px;
  line-height: 1.6;
}

.message.user .message-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom-right-radius: 4px;
}

.message.bot .message-content {
  background: rgba(255, 255, 255, 0.95);
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
}

.message-text {
  white-space: pre-wrap;
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 0.5rem;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); }
  30% { transform: translateY(-10px); }
}

.recommendations {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  padding: 1.5rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.recommendations h3 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 1.2rem;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.product-card {
  background: white;
  border-radius: 12px;
  padding: 1rem;
  border: 1px solid #eee;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.product-card:hover {
  border-color: #667eea;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.2);
}

.product-image {
  font-size: 2.5rem;
  text-align: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 0.75rem;
}

.product-info h4 {
  font-size: 0.95rem;
  color: #333;
  margin-bottom: 0.5rem;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.price {
  font-size: 1.2rem;
  font-weight: bold;
  color: #e91e63;
}

.rating {
  color: #ff9800;
  font-size: 0.9rem;
}

.product-reason {
  font-size: 0.85rem;
  color: #666;
  margin-bottom: 0.5rem;
}

.product-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
}

.tag {
  font-size: 0.75rem;
  padding: 0.2rem 0.5rem;
  background: #f0f0f0;
  border-radius: 4px;
  color: #666;
}

.product-actions {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  display: flex;
  gap: 0.25rem;
}

.action-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 50%;
  background: #f5f5f5;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.2s ease;
}

.action-btn:hover {
  background: #e0e0e0;
  transform: scale(1.1);
}

.recommendation-actions {
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.action-btn-main {
  padding: 0.75rem 2rem;
  border: none;
  border-radius: 25px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn-secondary {
  padding: 0.75rem 1.5rem;
  border: 2px solid #667eea;
  border-radius: 25px;
  background: white;
  color: #667eea;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn-main:hover,
.action-btn-secondary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.comparison-result {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  padding: 1.5rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.comparison-result h3 {
  margin-bottom: 1rem;
}

.comparison-result pre {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  overflow-x: auto;
  font-size: 0.9rem;
  line-height: 1.6;
  margin-bottom: 1rem;
}

.input-container {
  display: flex;
  gap: 1rem;
  margin-top: 1.5rem;
  background: rgba(255, 255, 255, 0.95);
  padding: 1rem;
  border-radius: 25px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.input-field {
  flex: 1;
  padding: 0.75rem 1.5rem;
  border: 2px solid #e0e0e0;
  border-radius: 25px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.3s ease;
}

.input-field:focus {
  border-color: #667eea;
}

.send-btn {
  padding: 0.75rem 2rem;
  border: none;
  border-radius: 25px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-btn:not(:disabled):hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.5);
}

.user-profile-panel {
  position: fixed;
  bottom: 100px;
  right: 20px;
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
  max-width: 300px;
  z-index: 50;
}

.user-profile-panel h3 {
  margin-bottom: 1rem;
  color: #333;
}

.profile-info p {
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  color: #666;
}

@media (max-width: 768px) {
  .app-main {
    padding: 1rem;
  }

  .product-grid {
    grid-template-columns: 1fr;
  }

  .message {
    max-width: 95%;
  }

  .quick-queries {
    flex-direction: column;
  }
}
</style>
