import sqlite3

# 连接到数据库
conn = sqlite3.connect('travel_planner.db')
cursor = conn.cursor()

# 检查所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('所有表:', [table[0] for table in tables])

# 检查itineraries表结构
cursor.execute("PRAGMA table_info(itineraries)")
columns = cursor.fetchall()
print('\nitineraries表列:')
for col in columns:
    print(f"  {col[1]}: {col[2]}")

# 尝试插入测试数据
try:
    cursor.execute("""
        INSERT INTO itineraries (destination, duration, budget, travelers, preferences, itinerary_data, user_id, total_expenses, created_at, updated_at) 
        VALUES ('测试', 5, 1000, 2, '测试', '{}', 1, 0, datetime('now'), datetime('now'))
    """)
    print('\n测试插入成功')
except Exception as e:
    print(f'\n测试插入失败: {e}')

conn.close()