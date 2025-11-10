import httpx
import json
from typing import List, Dict, Optional
from pydantic import BaseModel

class Location(BaseModel):
    name: str
    address: str
    longitude: float
    latitude: float
    type: Optional[str] = None

class MapService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://restapi.amap.com/v3"
        
    async def search_locations(self, keyword: str, city: Optional[str] = None) -> List[Location]:
        """搜索地点
        
        Args:
            keyword: 搜索关键词
            city: 城市名称（可选）
            
        Returns:
            地点列表
        """
        url = f"{self.base_url}/place/text"
        params = {
            "key": self.api_key,
            "keywords": keyword,
            "output": "json",
            "offset": 10
        }
        
        if city:
            params["city"] = city
            
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                data = response.json()
                
            if data.get("status") == "1" and data.get("pois"):
                locations = []
                for poi in data["pois"]:
                    location = Location(
                        name=poi.get("name", ""),
                        address=poi.get("address", ""),
                        longitude=float(poi.get("location", "0,0").split(",")[0]),
                        latitude=float(poi.get("location", "0,0").split(",")[1]),
                        type=poi.get("type", "")
                    )
                    locations.append(location)
                return locations
            else:
                return []
                
        except Exception as e:
            print(f"地图搜索错误: {e}")
            return []
    
    async def get_location_detail(self, location_id: str) -> Optional[Dict]:
        """获取地点详情
        
        Args:
            location_id: 地点ID
            
        Returns:
            地点详细信息
        """
        url = f"{self.base_url}/place/detail"
        params = {
            "key": self.api_key,
            "id": location_id,
            "output": "json"
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                data = response.json()
                
            if data.get("status") == "1" and data.get("pois"):
                return data["pois"][0]
            else:
                return None
                
        except Exception as e:
            print(f"获取地点详情错误: {e}")
            return None
    
    async def geocode_address(self, address: str, city: Optional[str] = None) -> Optional[Dict]:
        """地理编码（地址转坐标）
        
        Args:
            address: 地址
            city: 城市名称（可选）
            
        Returns:
            包含经纬度的字典
        """
        url = f"{self.base_url}/geocode/geo"
        params = {
            "key": self.api_key,
            "address": address,
            "output": "json"
        }
        
        if city:
            params["city"] = city
            
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                data = response.json()
                
            if data.get("status") == "1" and data.get("geocodes"):
                location = data["geocodes"][0].get("location", "0,0").split(",")
                return {
                    "longitude": float(location[0]),
                    "latitude": float(location[1]),
                    "formatted_address": data["geocodes"][0].get("formatted_address", "")
                }
            else:
                return None
                
        except Exception as e:
            print(f"地理编码错误: {e}")
            return None

# 创建地图服务实例
map_service = None

def init_map_service(api_key: str):
    """初始化地图服务"""
    global map_service
    map_service = MapService(api_key)

def get_map_service() -> MapService:
    """获取地图服务实例"""
    if map_service is None:
        raise RuntimeError("地图服务未初始化")
    return map_service