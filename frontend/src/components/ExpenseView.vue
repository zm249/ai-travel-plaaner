<template>
  <div class="expense-view">
    <div class="expense-header">
      <h3>费用管理</h3>
      <div class="expense-summary">
        <div class="summary-item">
          <span class="label">预算:</span>
          <span class="value budget">¥{{ budget }}</span>
        </div>
        <div class="summary-item">
          <span class="label">实际支出:</span>
          <span class="value actual">¥{{ totalActualCost }}</span>
        </div>
        <div class="summary-item">
          <span class="label">剩余预算:</span>
          <span class="value remaining" :class="{ 'over-budget': remainingBudget < 0 }">
            ¥{{ remainingBudget }}
          </span>
        </div>
      </div>
    </div>

    <div class="expense-actions">
      <button @click="showAddExpense = true" class="btn-add">
        <i class="icon-plus"></i> 添加费用
      </button>
      <button @click="loadExpenseStats" class="btn-stats">
        <i class="icon-chart"></i> 查看统计
      </button>
    </div>

    <!-- 费用列表 -->
    <div class="expense-list">
      <div v-if="loading" class="loading">加载费用记录中...</div>
      <div v-else-if="expenses.length === 0" class="no-expenses">
        暂无费用记录，点击上方按钮添加
      </div>
      <div v-else class="expense-items">
        <div 
          v-for="expense in expenses" 
          :key="expense.id"
          class="expense-item"
          :class="`category-${expense.category.toLowerCase()}`"
        >
          <div class="expense-info">
            <div class="expense-title">{{ expense.title }}</div>
            <div class="expense-details">
              <span class="expense-category">{{ getCategoryLabel(expense.category) }}</span>
              <span class="expense-date">{{ formatDate(expense.expense_date) }}</span>
              <span v-if="expense.description" class="expense-description">
                {{ expense.description }}
              </span>
            </div>
          </div>
          <div class="expense-amount">
            <span class="amount">¥{{ expense.amount }}</span>
            <button @click="deleteExpense(expense.id)" class="btn-delete">
              <i class="icon-trash"></i>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 添加费用弹窗 -->
    <div v-if="showAddExpense" class="modal-overlay" @click="showAddExpense = false">
      <div class="modal-content" @click.stop>
        <h4>添加费用记录</h4>
        <form @submit.prevent="addExpense">
          <div class="form-group">
            <label>费用名称</label>
            <input 
              v-model="newExpense.title" 
              type="text" 
              required
              placeholder="请输入费用名称"
            >
          </div>
          <div class="form-group">
            <label>金额</label>
            <input 
              v-model.number="newExpense.amount" 
              type="number" 
              step="0.01"
              required
              placeholder="请输入金额"
            >
          </div>
          <div class="form-group">
            <label>类别</label>
            <select v-model="newExpense.category" required>
              <option value="TRANSPORTATION">交通</option>
              <option value="ACCOMMODATION">住宿</option>
              <option value="FOOD">餐饮</option>
              <option value="ENTERTAINMENT">娱乐</option>
              <option value="SHOPPING">购物</option>
              <option value="OTHER">其他</option>
            </select>
          </div>
          <div class="form-group">
            <label>日期</label>
            <input 
              v-model="newExpense.expense_date" 
              type="date" 
              required
            >
          </div>
          <div class="form-group">
            <label>描述（可选）</label>
            <textarea 
              v-model="newExpense.description" 
              placeholder="请输入描述信息"
              rows="3"
            ></textarea>
          </div>
          <div class="form-actions">
            <button type="button" @click="showAddExpense = false" class="btn-cancel">
              取消
            </button>
            <button type="submit" class="btn-submit">
              添加
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 费用统计弹窗 -->
    <div v-if="showStats" class="modal-overlay" @click="showStats = false">
      <div class="modal-content stats-modal" @click.stop>
        <h4>费用统计</h4>
        <div v-if="expenseStats" class="stats-content">
          <div class="stats-summary">
            <div class="stat-item">
              <span class="stat-label">总支出:</span>
              <span class="stat-value">¥{{ expenseStats.total_expenses }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">预算:</span>
              <span class="stat-value">¥{{ expenseStats.budget }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">使用率:</span>
              <span class="stat-value">{{ expenseStats.usage_percentage }}%</span>
            </div>
          </div>
          <div class="category-breakdown">
            <h5>分类明细</h5>
            <div 
              v-for="category in expenseStats.category_breakdown" 
              :key="category.category"
              class="category-item"
            >
              <span class="category-label">{{ getCategoryLabel(category.category) }}</span>
              <span class="category-amount">¥{{ category.total }}</span>
              <span class="category-percentage">{{ category.percentage }}%</span>
            </div>
          </div>
        </div>
        <div class="modal-actions">
          <button @click="showStats = false" class="btn-close">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { API_BASE_URL } from '../config/api.js'
import { getAuthHeaders } from '../utils/auth.js'

export default {
  name: 'ExpenseView',
  props: {
    itineraryId: {
      type: Number,
      required: true
    },
    budget: {
      type: Number,
      required: true
    }
  },
  data() {
    return {
      expenses: [],
      loading: false,
      showAddExpense: false,
      showStats: false,
      expenseStats: null,
      newExpense: {
        title: '',
        amount: '',
        category: 'FOOD',
        expense_date: new Date().toISOString().split('T')[0],
        description: ''
      }
    }
  },
  computed: {
    totalActualCost() {
      return this.expenses.reduce((total, expense) => total + expense.amount, 0)
    },
    remainingBudget() {
      return this.budget - this.totalActualCost
    }
  },
  mounted() {
    this.loadExpenses()
  },
  methods: {
    async loadExpenses() {
      this.loading = true
      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${this.itineraryId}/expenses`, {
          method: 'GET',
          headers: getAuthHeaders()
        })

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' })
            return
          }
          throw new Error('加载费用记录失败')
        }

        this.expenses = await response.json()
      } catch (error) {
        console.error('加载费用记录失败:', error)
        alert('加载费用记录失败: ' + error.message)
      } finally {
        this.loading = false
      }
    },

    async addExpense() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${this.itineraryId}/expenses`, {
          method: 'POST',
          headers: getAuthHeaders(),
          body: JSON.stringify(this.newExpense)
        })

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' })
            return
          }
          throw new Error('添加费用记录失败')
        }

        const createdExpense = await response.json()
        this.expenses.push(createdExpense)
        this.showAddExpense = false
        this.resetNewExpense()
        
      } catch (error) {
        console.error('添加费用记录失败:', error)
        alert('添加费用记录失败: ' + error.message)
      }
    },

    async deleteExpense(expenseId) {
      if (!confirm('确定要删除这条费用记录吗？')) {
        return
      }

      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${this.itineraryId}/expenses/${expenseId}`, {
          method: 'DELETE',
          headers: getAuthHeaders()
        })

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' })
            return
          }
          throw new Error('删除费用记录失败')
        }

        this.expenses = this.expenses.filter(expense => expense.id !== expenseId)
        
      } catch (error) {
        console.error('删除费用记录失败:', error)
        alert('删除费用记录失败: ' + error.message)
      }
    },

    async loadExpenseStats() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/itineraries/${this.itineraryId}/expenses/stats`, {
          method: 'GET',
          headers: getAuthHeaders()
        })

        if (!response.ok) {
          if (response.status === 401) {
            this.$router.push({ name: 'login' })
            return
          }
          throw new Error('加载费用统计失败')
        }

        this.expenseStats = await response.json()
        this.showStats = true
        
      } catch (error) {
        console.error('加载费用统计失败:', error)
        alert('加载费用统计失败: ' + error.message)
      }
    },

    getCategoryLabel(category) {
      const categoryMap = {
        'TRANSPORTATION': '交通',
        'ACCOMMODATION': '住宿',
        'FOOD': '餐饮',
        'ENTERTAINMENT': '娱乐',
        'SHOPPING': '购物',
        'OTHER': '其他'
      }
      return categoryMap[category] || category
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString('zh-CN')
    },

    resetNewExpense() {
      this.newExpense = {
        title: '',
        amount: '',
        category: 'FOOD',
        expense_date: new Date().toISOString().split('T')[0],
        description: ''
      }
    }
  }
}
</script>

<style scoped>
.expense-view {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.expense-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1.5rem;
}

.expense-header h3 {
  margin: 0 0 1rem 0;
  font-size: 1.5rem;
}

.expense-summary {
  display: flex;
  gap: 2rem;
  flex-wrap: wrap;
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}

.summary-item .label {
  font-size: 0.9rem;
  opacity: 0.9;
}

.summary-item .value {
  font-size: 1.2rem;
  font-weight: bold;
}

.summary-item .value.budget {
  color: #e8f5e9;
}

.summary-item .value.actual {
  color: #ffeb3b;
}

.summary-item .value.remaining {
  color: #4caf50;
}

.summary-item .value.remaining.over-budget {
  color: #f44336;
}

.expense-actions {
  display: flex;
  gap: 1rem;
  padding: 1.5rem;
  border-bottom: 1px solid #e0e0e0;
}

.btn-add, .btn-stats {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-add {
  background: #42b983;
  color: white;
}

.btn-add:hover {
  background: #36a476;
}

.btn-stats {
  background: #667eea;
  color: white;
}

.btn-stats:hover {
  background: #5a67d8;
}

.expense-list {
  padding: 1.5rem;
}

.no-expenses {
  text-align: center;
  padding: 3rem;
  color: #666;
  font-size: 1.1rem;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.expense-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  margin-bottom: 0.75rem;
  border-radius: 8px;
  border-left: 4px solid;
  background: #f8f9fa;
  transition: all 0.2s;
}

.expense-item:hover {
  background: #e9ecef;
  transform: translateY(-1px);
}

.expense-item.category-transportation {
  border-left-color: #2196f3;
}

.expense-item.category-accommodation {
  border-left-color: #9c27b0;
}

.expense-item.category-food {
  border-left-color: #ff9800;
}

.expense-item.category-entertainment {
  border-left-color: #4caf50;
}

.expense-item.category-shopping {
  border-left-color: #f44336;
}

.expense-item.category-other {
  border-left-color: #607d8b;
}

.expense-info {
  flex: 1;
}

.expense-title {
  font-weight: bold;
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
  color: #2c3e50;
}

.expense-details {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  font-size: 0.9rem;
  color: #666;
}

.expense-category {
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
}

.expense-amount {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.expense-amount .amount {
  font-size: 1.2rem;
  font-weight: bold;
  color: #2c3e50;
}

.btn-delete {
  background: #f44336;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 0.5rem;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-delete:hover {
  background: #d32f2f;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  max-width: 500px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
}

.stats-modal {
  max-width: 600px;
}

.modal-content h4 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
  font-size: 1.3rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  color: #2c3e50;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 6px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #42b983;
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
}

.btn-cancel,
.btn-submit,
.btn-close {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-cancel {
  background: #e0e0e0;
  color: #666;
}

.btn-cancel:hover {
  background: #d0d0d0;
}

.btn-submit {
  background: #42b983;
  color: white;
}

.btn-submit:hover {
  background: #36a476;
}

.btn-close {
  background: #667eea;
  color: white;
}

.btn-close:hover {
  background: #5a67d8;
}

/* 统计内容 */
.stats-content {
  margin-bottom: 2rem;
}

.stats-summary {
  display: flex;
  justify-content: space-around;
  margin-bottom: 2rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-item {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 0.5rem;
}

.stat-value {
  display: block;
  font-size: 1.2rem;
  font-weight: bold;
  color: #2c3e50;
}

.category-breakdown {
  margin-top: 2rem;
}

.category-breakdown h5 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.category-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem;
  margin-bottom: 0.5rem;
  background: #f8f9fa;
  border-radius: 6px;
}

.category-label {
  font-weight: 500;
  color: #2c3e50;
}

.category-amount {
  font-weight: bold;
  color: #2c3e50;
}

.category-percentage {
  color: #666;
  font-size: 0.9rem;
}

.modal-actions {
  text-align: center;
  padding-top: 1rem;
  border-top: 1px solid #e0e0e0;
}

/* 图标 */
.icon-plus::before { content: '+'; }
.icon-chart::before { content: '📊'; }
.icon-trash::before { content: '🗑️'; }

@media (max-width: 768px) {
  .expense-summary {
    flex-direction: column;
    gap: 1rem;
  }
  
  .expense-actions {
    flex-direction: column;
  }
  
  .expense-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .expense-amount {
    width: 100%;
    justify-content: space-between;
  }
  
  .modal-content {
    padding: 1.5rem;
    margin: 1rem;
  }
  
  .stats-summary {
    flex-direction: column;
    gap: 1rem;
  }
}
</style>