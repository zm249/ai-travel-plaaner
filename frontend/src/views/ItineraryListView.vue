<template>
  <div class="itinerary-list-view">
    <div class="list-container">
      <h2>我的行程</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="itineraries.length === 0" class="empty">
        <p>还没有行程，<router-link to="/">立即创建一个</router-link></p>
      </div>
      <div v-else class="itinerary-list">
        <div 
          v-for="itinerary in itineraries" 
          :key="itinerary.id" 
          class="itinerary-item"
          @click="viewItinerary(itinerary)"
        >
          <div class="itinerary-header">
            <h3>{{ itinerary.destination }}</h3>
            <span class="date">{{ formatDate(itinerary.created_at) }}</span>
          </div>
          <div class="itinerary-info">
            <span>天数: {{ itinerary.duration }} 天</span>
            <span>预算: ¥{{ itinerary.budget }}</span>
            <span>人数: {{ itinerary.travelers }} 人</span>
          </div>
          <div class="itinerary-actions">
            <button 
              @click.stop="viewItinerary(itinerary)" 
              class="btn-view"
            >
              查看详情
            </button>
            <button 
              @click.stop="deleteItinerary(itinerary.id)" 
              class="btn-delete"
            >
              删除
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { API_BASE_URL } from '../config/api.js'
import { getAuthHeaders } from '../utils/auth.js'

export default {
  name: 'ItineraryListView',
  data() {
    return {
      itineraries: [],
      loading: true,
      error: null
    };
  },
  mounted() {
    this.loadItineraries();
  },
  methods: {
    async loadItineraries() {
      this.loading = true;
      this.error = null;

      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries`, {
          method: 'GET',
          headers: getAuthHeaders()
        });

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' });
            return;
          }
          throw new Error('加载行程列表失败');
        }

        const data = await response.json();
        this.itineraries = data;
      } catch (error) {
        console.error('加载行程列表失败:', error);
        this.error = error.message || '加载行程列表失败，请稍后重试';
      } finally {
        this.loading = false;
      }
    },
    viewItinerary(itinerary) {
      // 将行程数据存储到 sessionStorage
      const itineraryData = {
        ...itinerary.itinerary_data,
        id: itinerary.id,
        created_at: itinerary.created_at
      };
      sessionStorage.setItem('itinerary', JSON.stringify(itineraryData));
      this.$router.push({ name: 'itinerary', query: { id: itinerary.id } });
    },
    async deleteItinerary(id) {
      if (!confirm('确定要删除这个行程吗？')) {
        return;
      }

      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${id}`, {
          method: 'DELETE',
          headers: getAuthHeaders()
        });

        if (!response.ok) {
          throw new Error('删除行程失败');
        }

        // 重新加载列表
        this.loadItineraries();
      } catch (error) {
        console.error('删除行程失败:', error);
        alert('删除行程失败，请稍后重试');
      }
    },
    formatDate(dateString) {
      const date = new Date(dateString);
      return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      });
    }
  }
};
</script>

<style scoped>
.itinerary-list-view {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem;
}

.list-container h2 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.loading, .error, .empty {
  text-align: center;
  padding: 3rem;
}

.error {
  color: #c33;
}

.empty {
  color: #666;
}

.empty a {
  color: #42b983;
  text-decoration: none;
}

.empty a:hover {
  text-decoration: underline;
}

.itinerary-list {
  display: grid;
  gap: 1.5rem;
}

.itinerary-item {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1.5rem;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.itinerary-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.itinerary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.itinerary-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.5rem;
}

.date {
  color: #666;
  font-size: 0.9rem;
}

.itinerary-info {
  display: flex;
  gap: 1.5rem;
  margin-bottom: 1rem;
  color: #666;
}

.itinerary-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

.btn-view, .btn-delete {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s;
}

.btn-view {
  background-color: #42b983;
  color: white;
}

.btn-view:hover {
  background-color: #36a476;
}

.btn-delete {
  background-color: #dc3545;
  color: white;
}

.btn-delete:hover {
  background-color: #c82333;
}

@media (max-width: 768px) {
  .itinerary-list-view {
    padding: 1rem;
  }

  .itinerary-info {
    flex-direction: column;
    gap: 0.5rem;
  }

  .itinerary-actions {
    flex-direction: column;
  }

  .btn-view, .btn-delete {
    width: 100%;
  }
}
</style>

