<template>
  <div class="map-container">
    <div class="map-search" v-if="showSearch">
      <input
        v-model="searchKeyword"
        type="text"
        placeholder="搜索地点..."
        class="map-search-input"
        @keyup.enter="searchLocation"
      />
      <button @click="searchLocation" class="map-search-btn">搜索</button>
    </div>
    
    <div ref="mapContainer" class="map-view"></div>
    
    <div v-if="loading" class="map-loading">
      <div class="loading-spinner"></div>
      <p>地图加载中...</p>
    </div>
    
    <div v-if="searchResults.length > 0" class="search-results">
      <h4>搜索结果</h4>
      <div
        v-for="(result, index) in searchResults"
        :key="index"
        class="search-result-item"
        @click="selectLocation(result)"
      >
        <h5>{{ result.name }}</h5>
        <p>{{ result.address }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import AMapLoader from '@amap/amap-jsapi-loader'

export default {
  name: 'MapView',
  props: {
    center: {
      type: Object,
      default: () => ({ longitude: 116.397428, latitude: 39.90923 }) // 北京天安门
    },
    zoom: {
      type: Number,
      default: 11
    },
    markers: {
      type: Array,
      default: () => []
    },
    showSearch: {
      type: Boolean,
      default: true
    },
    apiKey: {
      type: String,
      default: ''
    },
    securityJsCode: {
      type: String,
      default: ''
    }
  },
  emits: ['marker-click', 'location-selected'],
  setup(props, { emit }) {
    const mapContainer = ref(null)
    const map = ref(null)
    const loading = ref(true)
    const searchKeyword = ref('')
    const searchResults = ref([])
    const markersRef = ref([])

    // 初始化地图
    const initMap = async () => {
      if (!props.apiKey) {
        console.warn('地图API密钥未配置')
        loading.value = false
        return
      }

      try {
        const AMap = await AMapLoader.load({
          key: props.apiKey,
          version: '2.0',
          plugins: ['AMap.ToolBar', 'AMap.Scale', 'AMap.Geolocation', 'AMap.PlaceSearch'],
          securityJsCode: props.securityJsCode || undefined
        })

        // 创建地图实例
        map.value = new AMap.Map(mapContainer.value, {
          center: [props.center.longitude, props.center.latitude],
          zoom: props.zoom,
          resizeEnable: true
        })

        // 添加控件
        map.value.addControl(new AMap.ToolBar())
        map.value.addControl(new AMap.Scale())
        map.value.addControl(new AMap.Geolocation())

        // 添加标记
        updateMarkers()

        loading.value = false
      } catch (error) {
        console.error('地图加载失败:', error)
        loading.value = false
      }
    }

    // 更新标记
    const updateMarkers = () => {
      if (!map.value) return

      // 清除现有标记
      markersRef.value.forEach(marker => {
        map.value.remove(marker)
      })
      markersRef.value = []

      // 添加新标记
      props.markers.forEach(markerData => {
        const marker = new AMap.Marker({
          position: [markerData.longitude, markerData.latitude],
          title: markerData.name,
          clickable: true
        })

        // 添加点击事件
        marker.on('click', () => {
          emit('marker-click', markerData)
        })

        map.value.add(marker)
        markersRef.value.push(marker)
      })

      // 自动调整视野
      if (markersRef.value.length > 0) {
        map.value.setFitView(markersRef.value)
      }
    }

    // 搜索地点
    const searchLocation = async () => {
      if (!searchKeyword.value.trim()) return

      try {
        // 使用后端API搜索
        const response = await fetch(
          `/api/locations/search?keyword=${encodeURIComponent(searchKeyword.value)}`
        )
        const result = await response.json()

        if (result.status === 'success') {
          searchResults.value = result.data
          
          // 在地图上显示搜索结果
          if (map.value && result.data.length > 0) {
            // 清除之前的搜索标记
            markersRef.value.forEach(marker => {
              if (marker.getExtData()?.isSearchResult) {
                map.value.remove(marker)
              }
            })

            // 添加搜索结果的标记
            result.data.forEach(location => {
              const marker = new AMap.Marker({
                position: [location.longitude, location.latitude],
                title: location.name,
                clickable: true,
                extData: { isSearchResult: true }
              })

              marker.on('click', () => {
                emit('location-selected', location)
              })

              map.value.add(marker)
              markersRef.value.push(marker)
            })

            // 调整视野到第一个结果
            if (result.data.length > 0) {
              map.value.setCenter([result.data[0].longitude, result.data[0].latitude])
            }
          }
        }
      } catch (error) {
        console.error('搜索失败:', error)
      }
    }

    // 选择地点
    const selectLocation = (location) => {
      emit('location-selected', location)
      searchResults.value = []
    }

    // 监听标记变化
    watch(() => props.markers, updateMarkers, { deep: true })

    onMounted(() => {
      initMap()
    })

    onUnmounted(() => {
      if (map.value) {
        map.value.destroy()
      }
    })

    return {
      mapContainer,
      loading,
      searchKeyword,
      searchResults,
      searchLocation,
      selectLocation
    }
  }
}
</script>

<style scoped>
.map-container {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.map-view {
  width: 100%;
  height: 400px;
  min-height: 300px;
}

.map-search {
  position: absolute;
  top: 20px;
  left: 20px;
  z-index: 1000;
  display: flex;
  gap: 10px;
  background: white;
  padding: 10px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.map-search-input {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  min-width: 200px;
}

.map-search-btn {
  padding: 8px 16px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
}

.map-search-btn:hover {
  background: #0056b3;
}

.map-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  background: rgba(255, 255, 255, 0.9);
  padding: 20px;
  border-radius: 8px;
  z-index: 1001;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.search-results {
  position: absolute;
  top: 80px;
  left: 20px;
  z-index: 999;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  max-width: 300px;
  max-height: 400px;
  overflow-y: auto;
}

.search-results h4 {
  margin: 0;
  padding: 12px;
  background: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
  font-size: 16px;
}

.search-result-item {
  padding: 12px;
  border-bottom: 1px solid #eee;
  cursor: pointer;
  transition: background 0.2s;
}

.search-result-item:hover {
  background: #f8f9fa;
}

.search-result-item h5 {
  margin: 0 0 4px 0;
  font-size: 14px;
  color: #333;
}

.search-result-item p {
  margin: 0;
  font-size: 12px;
  color: #666;
}

@media (max-width: 768px) {
  .map-search {
    top: 10px;
    left: 10px;
    right: 10px;
    flex-direction: column;
  }
  
  .map-search-input {
    min-width: auto;
  }
  
  .search-results {
    top: 120px;
    left: 10px;
    right: 10px;
    max-width: none;
  }
}
</style>