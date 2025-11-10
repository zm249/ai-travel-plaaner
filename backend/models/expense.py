"""
费用记录数据模型
"""
from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base


class ExpenseCategory(str, enum.Enum):
    """费用类别枚举"""
    TRANSPORTATION = "交通"
    ACCOMMODATION = "住宿"
    FOOD = "餐饮"
    ATTRACTION = "景点门票"
    SHOPPING = "购物"
    ENTERTAINMENT = "娱乐"
    OTHER = "其他"


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    title = Column(String, nullable=False)  # 费用标题
    amount = Column(Float, nullable=False)  # 金额
    category = Column(Enum(ExpenseCategory), nullable=False)  # 类别
    description = Column(Text)  # 描述
    expense_date = Column(DateTime, nullable=False)  # 消费日期
    
    # 关联行程
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    itinerary = relationship("Itinerary", back_populates="expenses")
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)