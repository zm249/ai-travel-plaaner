"""
费用管理服务
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from models.expense import Expense, ExpenseCategory
from models.itinerary import Itinerary
from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Dict
import dateutil.parser


class ExpenseCreate(BaseModel):
    """费用创建模型"""
    title: str
    amount: float
    category: ExpenseCategory
    description: Optional[str] = None
    expense_date: datetime

    @field_validator('category', mode='before')
    def parse_category(cls, v):
        """支持英文和中文分类名称"""
        if isinstance(v, str):
            # 如果已经是中文，直接返回
            if v in [item.value for item in ExpenseCategory]:
                return v
            
            # 英文到中文的映射
            category_mapping = {
                'TRANSPORTATION': '交通',
                'TRANSPORT': '交通',
                'ACCOMMODATION': '住宿',
                'HOTEL': '住宿',
                'FOOD': '餐饮',
                'MEAL': '餐饮',
                'ATTRACTION': '景点门票',
                'TICKET': '景点门票',
                'SHOPPING': '购物',
                'ENTERTAINMENT': '娱乐',
                'OTHER': '其他'
            }
            
            # 尝试映射英文分类
            upper_v = v.upper()
            if upper_v in category_mapping:
                return category_mapping[upper_v]
            
            # 如果既不是中文也不是支持的英文，保持原样让枚举验证处理
            return v
        
        return v

    @field_validator('expense_date', mode='before')
    def parse_expense_date(cls, v):
        """解析日期字符串"""
        if isinstance(v, str):
            try:
                return dateutil.parser.parse(v)
            except Exception:
                raise ValueError('无效的日期格式')
        return v

    @field_validator('amount')
    def validate_amount(cls, v):
        """验证金额必须为正数"""
        if v <= 0:
            raise ValueError('金额必须大于0')
        return v

    @field_validator('title')
    def validate_title(cls, v):
        """验证标题不能为空"""
        if not v or not v.strip():
            raise ValueError('费用标题不能为空')
        return v.strip()


class ExpenseResponse(BaseModel):
    """费用响应模型"""
    id: int
    title: str
    amount: float
    category: str
    description: Optional[str]
    expense_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryBreakdown(BaseModel):
    """分类统计模型"""
    category: str
    total: float
    percentage: float


class ExpenseStats(BaseModel):
    """费用统计模型"""
    total_expenses: float
    budget: float
    usage_percentage: float
    category_breakdown: List[CategoryBreakdown]


class ExpenseService:
    """费用管理服务类"""
    
    @staticmethod
    def create_expense(db: Session, itinerary_id: int, expense_data: ExpenseCreate, user_id: int) -> Expense:
        """创建费用记录"""
        # 验证行程属于当前用户
        itinerary = db.query(Itinerary).filter(
            Itinerary.id == itinerary_id,
            Itinerary.user_id == user_id
        ).first()
        
        if not itinerary:
            raise ValueError("行程不存在或无权限访问")
        
        # 创建费用记录
        expense = Expense(
            title=expense_data.title,
            amount=expense_data.amount,
            category=expense_data.category,
            description=expense_data.description,
            expense_date=expense_data.expense_date,
            itinerary_id=itinerary_id
        )
        
        db.add(expense)
        db.commit()
        db.refresh(expense)
        
        # 更新行程总费用
        ExpenseService.update_itinerary_total_expense(db, itinerary_id)
        
        return expense
    
    @staticmethod
    def get_expenses_by_itinerary(db: Session, itinerary_id: int, user_id: int) -> List[Expense]:
        """获取行程的所有费用记录"""
        # 验证行程属于当前用户
        itinerary = db.query(Itinerary).filter(
            Itinerary.id == itinerary_id,
            Itinerary.user_id == user_id
        ).first()
        
        if not itinerary:
            raise ValueError("行程不存在或无权限访问")
        
        return db.query(Expense).filter(
            Expense.itinerary_id == itinerary_id
        ).order_by(Expense.expense_date.desc()).all()
    
    @staticmethod
    def delete_expense(db: Session, expense_id: int, user_id: int) -> bool:
        """删除费用记录"""
        expense = db.query(Expense).join(Itinerary).filter(
            Expense.id == expense_id,
            Itinerary.user_id == user_id
        ).first()
        
        if not expense:
            return False
        
        itinerary_id = expense.itinerary_id
        db.delete(expense)
        db.commit()
        
        # 更新行程总费用
        ExpenseService.update_itinerary_total_expense(db, itinerary_id)
        
        return True
    
    @staticmethod
    def update_itinerary_total_expense(db: Session, itinerary_id: int) -> None:
        """更新行程总费用"""
        total = db.query(Expense.amount).filter(
            Expense.itinerary_id == itinerary_id
        ).scalar() or 0
        
        itinerary = db.query(Itinerary).filter(Itinerary.id == itinerary_id).first()
        if itinerary:
            itinerary.total_expenses = int(total * 100)  # 转换为分
            db.commit()
    
    @staticmethod
    def get_expense_stats(db: Session, itinerary_id: int, budget: float) -> ExpenseStats:
        """获取费用统计信息"""
        expenses = db.query(Expense).filter(Expense.itinerary_id == itinerary_id).all()
        
        if not expenses:
            return ExpenseStats(
                total_expenses=0,
                budget=budget,
                usage_percentage=0,
                category_breakdown=[]
            )
        
        # 总费用
        total_expenses = sum(expense.amount for expense in expenses)
        usage_percentage = (total_expenses / budget * 100) if budget > 0 else 0
        
        # 分类统计
        category_totals = {}
        for expense in expenses:
            category = expense.category.value
            category_totals[category] = category_totals.get(category, 0) + expense.amount
        
        # 生成分类明细
        category_breakdown = []
        for category, total in category_totals.items():
            percentage = (total / total_expenses * 100) if total_expenses > 0 else 0
            category_breakdown.append(CategoryBreakdown(
                category=category,
                total=total,
                percentage=round(percentage, 1)
            ))
        
        return ExpenseStats(
            total_expenses=total_expenses,
            budget=budget,
            usage_percentage=round(usage_percentage, 1),
            category_breakdown=category_breakdown
        )