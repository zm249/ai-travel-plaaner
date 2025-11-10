// API 配置
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// 地图配置
export const MAP_CONFIG = {
  apiKey: import.meta.env.VITE_AMAP_API_KEY || '',
  securityJsCode: import.meta.env.VITE_AMAP_SECURITY_CODE || '',
  version: '2.0'
}

