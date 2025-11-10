"""
行程数据模型
"""
from sqlalchemy import Column, Integer, String, ForeignKey, Text, JSON, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


# 移除 ExpenseRecord 类，使用 expense.py 中的 Expense 模型


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    destination = Column(String, nullable=False, index=True)
    duration = Column(Integer, nullable=False)
    budget = Column(Integer, nullable=False)
    travelers = Column(Integer, nullable=False)
    preferences = Column(Text)
    
    # 行程数据（JSON 格式存储）
    itinerary_data = Column(JSON, nullable=False)  # 存储完整的行程数据
    
    # 关联用户
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="itineraries")
    
    # 费用相关字段
    total_expenses = Column(Integer, default=0)  # 总实际费用
    
    # 关联费用记录
    expenses = relationship("Expense", back_populates="itinerary", cascade="all, delete-orphan")
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

