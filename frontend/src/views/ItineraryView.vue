<template>
  <div class="itinerary-view">
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="error" class="error">
      <p>{{ error }}</p>
      <button @click="$router.push({ name: 'home' })">返回首页</button>
    </div>
    <div v-else-if="itinerary" class="itinerary-container">
      <div class="itinerary-header">
        <h2>{{ itinerary.destination }} 旅行计划</h2>
        <div class="trip-info">
          <span>天数: {{ itinerary.duration }} 天</span>
          <span>预算: ¥{{ itinerary.budget }}</span>
          <span>人数: {{ itinerary.travelers }} 人</span>
        </div>
        <div class="total-cost">
          <strong>预估总费用: ¥{{ itinerary.total_estimated_cost }}</strong>
        </div>
      </div>

      <!-- 地图展示区域 -->
      <div class="map-section" v-if="mapMarkers.length > 0">
        <h3>景点地图</h3>
        <MapView
          :center="mapCenter"
          :markers="mapMarkers"
          :show-search="false"
          :api-key="mapApiKey"
          :security-js-code="mapSecurityCode"
          @marker-click="onMarkerClick"
          class="itinerary-map"
        />
      </div>

      <div class="itinerary-content">
        <div 
          v-for="day in itinerary.itinerary" 
          :key="day.day" 
          class="day-card"
        >
          <h3>第 {{ day.day }} 天</h3>
          <div class="activities">
            <div 
              v-for="(activity, index) in day.activities" 
              :key="index" 
              class="activity-item"
            >
              <div class="activity-time">{{ activity.time }}</div>
              <div class="activity-details">
                <h4>{{ activity.activity }}</h4>
                <p>{{ activity.description }}</p>
                <span class="activity-cost">费用: ¥{{ activity.estimated_cost }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="itinerary.tips && itinerary.tips.length > 0" class="tips-section">
        <h3>旅行提示</h3>
        <ul>
          <li v-for="(tip, index) in itinerary.tips" :key="index">{{ tip }}</li>
        </ul>
      </div>

      <!-- 费用管理 -->
      <div class="expense-section" v-if="itinerary.id">
        <ExpenseView
          :itinerary-id="itinerary.id"
          :budget="itinerary.budget"
        />
      </div>

      <div class="actions">
        <button @click="$router.push({ name: 'home' })" class="btn-primary">
          重新规划
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { API_BASE_URL, MAP_CONFIG } from '../config/api.js'
import { getAuthHeaders } from '../utils/auth.js'
import MapView from '../components/MapView.vue'
import ExpenseView from '../components/ExpenseView.vue'

export default {
  name: 'ItineraryView',
  components: {
    MapView,
    ExpenseView
  },
  data() {
    return {
      itinerary: null,
      loading: true,
      error: null,
      mapApiKey: MAP_CONFIG.apiKey, // 从配置文件获取
      mapSecurityCode: MAP_CONFIG.securityJsCode, // 安全密钥
      mapCenter: { longitude: 116.397428, latitude: 39.90923 }, // 默认北京
      mapMarkers: []
    };
  },
  mounted() {
    this.loadItinerary();
  },
  methods: {
    async loadItinerary() {
      try {
        // 优先从 sessionStorage 加载（新生成的行程）
        const stored = sessionStorage.getItem('itinerary');
        if (stored) {
          this.itinerary = JSON.parse(stored);
          await this.extractMapData();
          this.loading = false;
          return;
        }

        // 如果有 ID，从数据库加载
        const itineraryId = this.$route.query.id;
        if (itineraryId) {
          await this.loadItineraryFromDB(itineraryId);
          return;
        }

        // 都没有，显示错误
        this.error = '未找到行程数据，请重新规划';
        this.loading = false;
      } catch (error) {
        console.error('加载行程数据出错:', error);
        this.error = '加载行程数据失败';
        this.loading = false;
      }
    },
    async loadItineraryFromDB(itineraryId) {
      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${itineraryId}`, {
          method: 'GET',
          headers: getAuthHeaders()
        });

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' });
            return;
          }
          throw new Error('加载行程失败');
        }

        const data = await response.json();
        // 将数据库中的行程数据转换为展示格式
        this.itinerary = {
          ...data.itinerary_data,
          id: data.id,
          created_at: data.created_at
        };
        await this.extractMapData();
        this.loading = false;
      } catch (error) {
        console.error('从数据库加载行程失败:', error);
        this.error = '加载行程数据失败';
        this.loading = false;
      }
    },
    async extractMapData() {
      // 从行程数据中提取景点位置信息
      if (!this.itinerary || !this.itinerary.itinerary) return;

      const markers = [];
      let totalLongitude = 0;
      let totalLatitude = 0;
      let validLocations = 0;

      // 首先获取目的地的真实坐标
      if (this.itinerary.destination) {
        try {
          const response = await fetch(`${API_BASE_URL}/api/locations/geocode?address=${encodeURIComponent(this.itinerary.destination)}`, {
            method: 'GET',
            headers: getAuthHeaders()
          });

          if (response.ok) {
            const data = await response.json();
            if (data.data && data.data.longitude && data.data.latitude) {
              // 设置目的地城市中心为地图中心
              this.mapCenter = {
                longitude: data.data.longitude,
                latitude: data.data.latitude
              };
            }
          }
        } catch (error) {
          console.warn('获取目的地坐标失败，使用默认坐标:', error);
        }
      }

      this.itinerary.itinerary.forEach(day => {
        if (day.activities) {
          day.activities.forEach(activity => {
            // 尝试从活动描述中提取位置信息
            if (activity.activity) {
              let longitude, latitude;
              
              // 如果有具体的位置信息，使用目的地的相对坐标
              if (this.mapCenter.longitude !== 116.397428) {
                // 基于目的地中心生成相对坐标，使景点分布更合理
                const angle = Math.random() * 2 * Math.PI;
                const distance = 0.01 + Math.random() * 0.02; // 0.01-0.03度的距离
                longitude = this.mapCenter.longitude + Math.cos(angle) * distance;
                latitude = this.mapCenter.latitude + Math.sin(angle) * distance;
              } else {
                // 回退到默认的北京坐标
                longitude = 116.397428 + (Math.random() - 0.5) * 0.1;
                latitude = 39.90923 + (Math.random() - 0.5) * 0.1;
              }
              
              markers.push({
                name: activity.activity,
                address: activity.location || activity.description || '',
                longitude: longitude,
                latitude: latitude,
                type: '旅游景点',
                day: day.day,
                time: activity.time
              });

              totalLongitude += longitude;
              totalLatitude += latitude;
              validLocations++;
            }
          });
        }
      });

      this.mapMarkers = markers;
      
      // 如果有有效的景点位置，重新计算地图中心为景点的平均位置
      if (validLocations > 0) {
        this.mapCenter = {
          longitude: totalLongitude / validLocations,
          latitude: totalLatitude / validLocations
        };
      }
    },
    onMarkerClick(markerData) {
      // 处理标记点击事件
      console.log('点击了标记:', markerData);
      // 可以在这里添加显示详细信息的功能
      alert(`景点: ${markerData.name}\n时间: 第${markerData.day}天 ${markerData.time}\n地址: ${markerData.address}`);
    }
  }
};
</script>

<style scoped>
.itinerary-view {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem;
}

.loading, .error {
  text-align: center;
  padding: 3rem;
}

.error p {
  color: #c33;
  margin-bottom: 1rem;
}

.itinerary-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.itinerary-header {
  background: linear-gradient(135deg, #42b983 0%, #36a476 100%);
  color: white;
  padding: 2rem;
  text-align: center;
}

.itinerary-header h2 {
  margin: 0 0 1rem 0;
  font-size: 2rem;
}

.trip-info {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin: 1rem 0;
  flex-wrap: wrap;
}

.trip-info span {
  background: rgba(255,255,255,0.2);
  padding: 0.5rem 1rem;
  border-radius: 20px;
}

.total-cost {
  margin-top: 1rem;
  font-size: 1.2rem;
}

.itinerary-content {
  padding: 2rem;
}

.day-card {
  margin-bottom: 2rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
}

.day-card h3 {
  background: #f5f5f5;
  margin: 0;
  padding: 1rem;
  border-bottom: 2px solid #42b983;
  color: #2c3e50;
}

.activities {
  padding: 1rem;
}

.activity-item {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.2s;
}

.activity-item:hover {
  background-color: #f9f9f9;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-time {
  min-width: 80px;
  font-weight: bold;
  color: #42b983;
  font-size: 1.1rem;
}

.activity-details {
  flex: 1;
}

.activity-details h4 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.activity-details p {
  margin: 0.5rem 0;
  color: #666;
  line-height: 1.6;
}

.activity-cost {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.25rem 0.75rem;
  background: #e8f5e9;
  color: #2e7d32;
  border-radius: 12px;
  font-size: 0.9rem;
}

.tips-section {
  margin: 2rem;
  padding: 1.5rem;
  background: #fff9e6;
  border-left: 4px solid #ffc107;
  border-radius: 4px;
}

.tips-section h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
}

.tips-section ul {
  margin: 0;
  padding-left: 1.5rem;
}

.tips-section li {
  margin: 0.5rem 0;
  line-height: 1.6;
  color: #555;
}

.actions {
  padding: 2rem;
  text-align: center;
  border-top: 1px solid #e0e0e0;
}

.btn-primary {
  padding: 0.75rem 2rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s;
}

.btn-primary:hover {
  background-color: #36a476;
}

.map-section {
  margin: 2rem;
  padding: 1.5rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.map-section h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  text-align: center;
}

.itinerary-map {
  height: 400px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.expense-section {
  margin: 2rem;
}

@media (max-width: 768px) {
  .itinerary-view {
    padding: 1rem;
  }
  
  .map-section {
    margin: 1rem;
    padding: 1rem;
  }
  
  .itinerary-map {
    height: 300px;
  }

  .trip-info {
    flex-direction: column;
    gap: 0.5rem;
  }

  .activity-item {
    flex-direction: column;
  }

  .activity-time {
    min-width: auto;
  }
}
</style>

