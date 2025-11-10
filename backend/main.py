from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.security import HTTPBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
import os
import json
from dotenv import load_dotenv
from typing import List, Optional
from services.ai_service import AIService
from database import get_db, init_db
from services.auth_service import (
    create_user, authenticate_user, create_access_token,
    get_user_by_username, get_user_by_email
)
from services.map_service import init_map_service, get_map_service, Location
from dependencies import get_current_user
from models.user import User
from models.itinerary import Itinerary
from models.expense import Expense, ExpenseCategory
from services.expense_service import ExpenseService, ExpenseCreate, ExpenseResponse, ExpenseStats
from datetime import datetime
from starlette.responses import JSONResponse

load_dotenv()

app = FastAPI(title="AI Travel Planner API")

# 添加请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"[REQUEST] {request.method} {request.url}")
    if request.method == "POST" and "expenses" in str(request.url):
        try:
            body = await request.body()
            if body:
                print(f"[REQUEST BODY] {body.decode()}")
        except Exception as e:
            print(f"[REQUEST BODY ERROR] {e}")
    
    response = await call_next(request)
    return response

# 处理验证错误
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print(f"[VALIDATION ERROR] URL: {request.url}")
    print(f"[VALIDATION ERROR] 错误详情: {exc.errors()}")
    print(f"[VALIDATION ERROR] 请求体: {exc.body}")
    
    # 确保错误信息可以被JSON序列化
    errors = []
    for error in exc.errors():
        error_dict = {
            "type": error.get("type", ""),
            "loc": list(error.get("loc", [])),
            "msg": str(error.get("msg", "")),
            "input": error.get("input")
        }
        if "ctx" in error:
            error_dict["ctx"] = str(error.get("ctx", {}))
        errors.append(error_dict)
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "请求数据验证失败",
            "errors": errors,
            "body": exc.body
        }
    )

# 处理其他异常
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    print(f"[VALUE ERROR] URL: {request.url}")
    print(f"[VALUE ERROR] 错误信息: {str(exc)}")
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": str(exc),
            "error_type": "value_error"
        }
    )

# 处理所有未捕获的异常
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    print(f"[GENERAL ERROR] URL: {request.url}")
    print(f"[GENERAL ERROR] 错误类型: {type(exc).__name__}")
    print(f"[GENERAL ERROR] 错误信息: {str(exc)}")
    import traceback
    print(f"[GENERAL ERROR] 详细错误: {traceback.format_exc()}")
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": f"服务器内部错误: {type(exc).__name__}",
            "error_type": type(exc).__name__,
            "error_message": str(exc)
        }
    )

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
@app.on_event("startup")
async def startup_event():
    init_db()
    # 初始化地图服务
    map_api_key = os.getenv("AMAP_API_KEY", "")
    if map_api_key:
        init_map_service(map_api_key)

# 初始化 AI 服务
ai_service = AIService()

# 请求模型
class TravelRequest(BaseModel):
    destination: str
    duration: int
    budget: int
    travelers: int
    preferences: str


class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str


class ItineraryResponse(BaseModel):
    id: int
    destination: str
    duration: int
    budget: int
    travelers: int
    preferences: Optional[str]
    itinerary_data: dict
    created_at: datetime
    
    class Config:
        from_attributes = True


class LocationSearchRequest(BaseModel):
    keyword: str
    city: Optional[str] = None

@app.get("/")
def read_root():
    return {
        "message": "AI Travel Planner API",
        "version": "1.0.0",
        "status": "running"
    }

@app.post("/api/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    用户注册 API
    """
    # 检查用户名是否已存在
    if get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建用户
    user = create_user(
        db=db,
        username=user_data.username,
        email=user_data.email,
        password=user_data.password
    )
    
    # 生成访问令牌
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username
    )


@app.post("/api/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录 API
    """
    user = authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 生成访问令牌
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username
    )


@app.get("/api/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "created_at": current_user.created_at
    }


@app.post("/api/generate-itinerary")
async def generate_itinerary(
    request: TravelRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    生成旅行计划的 API 端点（需要认证）
    
    使用 AI 服务生成个性化旅行计划，并保存到数据库。
    如果未配置 AI API Key，将返回增强的模拟数据。
    """
    try:
        # 验证输入
        if request.duration <= 0:
            raise HTTPException(status_code=400, detail="旅行天数必须大于0")
        if request.budget <= 0:
            raise HTTPException(status_code=400, detail="预算必须大于0")
        if request.travelers <= 0:
            raise HTTPException(status_code=400, detail="同行人数必须大于0")
        
        # 调用 AI 服务生成行程
        itinerary_data = await ai_service.generate_itinerary(
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            travelers=request.travelers,
            preferences=request.preferences
        )
        
        # 保存行程到数据库
        db_itinerary = Itinerary(
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            travelers=request.travelers,
            preferences=request.preferences,
            itinerary_data=itinerary_data,
            user_id=current_user.id
        )
        db.add(db_itinerary)
        db.commit()
        db.refresh(db_itinerary)
        
        # 返回生成的行程数据（包含数据库ID）
        return {
            **itinerary_data,
            "id": db_itinerary.id,
            "created_at": db_itinerary.created_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"生成行程时出错: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"生成行程时出错: {str(e)}"
        )


@app.get("/api/itineraries", response_model=List[ItineraryResponse])
async def get_itineraries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的所有行程列表
    """
    itineraries = db.query(Itinerary).filter(
        Itinerary.user_id == current_user.id
    ).order_by(Itinerary.created_at.desc()).all()
    
    return itineraries


@app.get("/api/itineraries/{itinerary_id}", response_model=ItineraryResponse)
async def get_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定行程的详情
    """
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    return itinerary


@app.delete("/api/itineraries/{itinerary_id}")
async def delete_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除指定行程
    """
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    db.delete(itinerary)
    db.commit()
    
    return {"message": "行程已删除"}


@app.post("/api/itineraries/{itinerary_id}/expenses", response_model=ExpenseResponse)
async def create_expense(
    itinerary_id: int,
    expense_data: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建费用记录
    """
    print(f"[DEBUG] 创建费用记录请求 - 行程ID: {itinerary_id}, 用户ID: {current_user.id}")
    print(f"[DEBUG] 请求数据: {expense_data.dict()}")
    
    # 验证行程存在且属于当前用户
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        print(f"[DEBUG] 行程不存在或无权限 - 行程ID: {itinerary_id}, 用户ID: {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    try:
        expense = ExpenseService.create_expense(
            db=db,
            itinerary_id=itinerary_id,
            expense_data=expense_data,
            user_id=current_user.id
        )
        print(f"[DEBUG] 费用记录创建成功 - ID: {expense.id}")
        return expense
    except ValueError as e:
        print(f"[DEBUG] 业务逻辑验证错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{str(e)}"
        )
    except Exception as e:
        print(f"[DEBUG] 创建费用记录失败: {str(e)}")
        import traceback
        print(f"[DEBUG] 详细错误信息: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建费用记录失败: {str(e)}"
        )


@app.get("/api/itineraries/{itinerary_id}/expenses", response_model=List[ExpenseResponse])
async def get_expenses(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定行程的所有费用记录
    """
    # 验证行程存在且属于当前用户
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    expenses = ExpenseService.get_expenses_by_itinerary(db, itinerary_id, current_user.id)
    return expenses


@app.delete("/api/itineraries/{itinerary_id}/expenses/{expense_id}")
async def delete_expense(
    itinerary_id: int,
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除费用记录
    """
    # 验证行程存在且属于当前用户
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    success = ExpenseService.delete_expense(db, expense_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="费用记录不存在"
        )
    
    return {"message": "费用记录已删除"}


@app.get("/api/itineraries/{itinerary_id}/expenses/stats", response_model=ExpenseStats)
async def get_expense_stats(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取费用统计信息
    """
    # 验证行程存在且属于当前用户
    itinerary = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.user_id == current_user.id
    ).first()
    
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="行程不存在"
        )
    
    stats = ExpenseService.get_expense_stats(db, itinerary_id, itinerary.budget)
    return stats


@app.get("/api/locations/search")
async def search_locations(
    keyword: str,
    city: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """
    地点搜索 API
    根据关键词搜索地点信息
    """
    try:
        map_service = get_map_service()
        locations = await map_service.search_locations(keyword, city)
        return {
            "status": "success",
            "data": locations,
            "count": len(locations)
        }
    except RuntimeError:
        # 如果地图服务未初始化，返回模拟数据
        return {
            "status": "success",
            "data": [
                {
                    "name": f"{keyword}风景区",
                    "address": "模拟地址",
                    "longitude": 116.397428,
                    "latitude": 39.90923,
                    "type": "旅游景点"
                }
            ],
            "count": 1,
            "message": "地图服务未配置，返回模拟数据"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"搜索地点时出错: {str(e)}"
        )

@app.get("/api/locations/geocode")
async def geocode_address(
    address: str,
    city: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """
    地理编码 API
    将地址转换为经纬度坐标
    """
    try:
        map_service = get_map_service()
        result = await map_service.geocode_address(address, city)
        if result:
            return {
                "status": "success",
                "data": result
            }
        else:
            return {
                "status": "error",
                "message": "地址解析失败，未找到对应坐标",
                "data": {
                    "longitude": 116.397428,
                    "latitude": 39.90923,
                    "formatted_address": "北京市"
                }
            }
    except RuntimeError:
        # 如果地图服务未初始化，返回默认的北京坐标
        return {
            "status": "success",
            "data": {
                "longitude": 116.397428,
                "latitude": 39.90923,
                "formatted_address": "北京市"
            },
            "message": "地图服务未配置，返回默认坐标"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"地理编码时出错: {str(e)}"
        )