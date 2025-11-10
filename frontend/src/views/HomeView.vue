<template>
  <div class="home-view">
    <div class="trip-form">
      <h2>开启您的智能旅行</h2>
      <form @submit.prevent="submitForm">
        <div class="form-group">
          <label for="destination">目的地</label>
          <input type="text" id="destination" v-model="form.destination" placeholder="例如：日本" required>
        </div>
        <div class="form-group">
          <label for="duration">旅行天数</label>
          <input type="number" id="duration" v-model.number="form.duration" placeholder="例如：5" required>
        </div>
        <div class="form-group">
          <label for="budget">预算 (元)</label>
          <input type="number" id="budget" v-model.number="form.budget" placeholder="例如：10000" required>
        </div>
        <div class="form-group">
          <label for="travelers">同行人数</label>
          <input type="number" id="travelers" v-model.number="form.travelers" placeholder="例如：2" required>
        </div>
        <div class="form-group">
          <label for="preferences">旅行偏好</label>
          <div class="textarea-with-voice">
            <textarea id="preferences" v-model="form.preferences" placeholder="例如：喜欢美食和动漫，带孩子" required></textarea>
            <VoiceInput 
              v-model="form.preferences" 
              @transcript="handleTranscript"
            />
          </div>
        </div>
        <button type="submit" :disabled="loading">
          {{ loading ? '生成中...' : '生成行程' }}
        </button>
        <div v-if="error" class="error-message">{{ error }}</div>
      </form>
    </div>
  </div>
</template>

<script>
import { API_BASE_URL } from '../config/api.js'
import { getAuthHeaders } from '../utils/auth.js'
import VoiceInput from '../components/VoiceInput.vue'

export default {
  name: 'HomeView',
  components: {
    VoiceInput
  },
  data() {
    return {
      form: {
        destination: '',
        duration: null,
        budget: null,
        travelers: null,
        preferences: ''
      },
      loading: false,
      error: null
    };
  },
  methods: {
    handleTranscript(transcript) {
      // 处理语音识别结果
      if (transcript && !this.form.preferences.includes(transcript)) {
        // 如果识别结果不在现有文本中，追加到末尾
        this.form.preferences = this.form.preferences 
          ? this.form.preferences + ' ' + transcript 
          : transcript;
      }
    },
    async submitForm() {
      this.loading = true;
      this.error = null;
      
      try {
        const response = await fetch(`${API_BASE_URL}/api/generate-itinerary`, {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify(this.form)
        });
        
        if (!response.ok) {
          if (response.status === 401) {
            // Token 过期，跳转到登录页
            this.$router.push({ name: 'login' });
            return;
          }
          const errorData = await response.json().catch(() => ({}));
          throw new Error(errorData.detail || '网络响应不正常');
        }
        
        const data = await response.json();
        
        if (data.error) {
          throw new Error(data.error);
        }
        
        // 将行程数据存储到 sessionStorage，然后跳转
        sessionStorage.setItem('itinerary', JSON.stringify(data));
        this.$router.push({ name: 'itinerary', query: { id: data.id } });
      } catch (error) {
        console.error('生成行程时出错:', error);
        this.error = error.message || '生成行程失败，请稍后重试。';
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>

<style scoped>
.home-view {
  display: flex;
  justify-content: center;
  padding: 2rem;
}

.trip-form {
  width: 100%;
  max-width: 500px;
  padding: 2rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

h2 {
  margin-bottom: 1.5rem;
  color: #2c3e50;
}

.form-group {
  margin-bottom: 1.5rem;
  text-align: left;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  color: #2c3e50;
}

input, textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-sizing: border-box;
  font-size: 1rem;
}

textarea {
  min-height: 80px;
  resize: vertical;
}

.textarea-with-voice {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

button {
  width: 100%;
  padding: 0.75rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s;
}

button:hover:not(:disabled) {
  background-color: #36a476;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.error-message {
  margin-top: 1rem;
  padding: 0.75rem;
  background-color: #fee;
  color: #c33;
  border-radius: 4px;
  text-align: left;
}
</style>

