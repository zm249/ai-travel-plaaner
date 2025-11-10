"""
测试数据库和模型设置
运行此脚本来检查配置是否正确
"""
import sys

def test_setup():
    print("=" * 50)
    print("测试数据库和模型设置")
    print("=" * 50)
    
    # 测试 1: 数据库连接
    try:
        print("\n[1] 测试数据库连接...")
        from database import init_db, engine
        print("✓ 数据库模块导入成功")
    except Exception as e:
        print(f"✗ 数据库模块导入失败: {e}")
        return False
    
    # 测试 2: 模型导入
    try:
        print("\n[2] 测试模型导入...")
        from models import User, Itinerary
        print("✓ 模型导入成功")
    except Exception as e:
        print(f"✗ 模型导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 测试 3: 数据库初始化
    try:
        print("\n[3] 测试数据库初始化...")
        init_db()
        print("✓ 数据库初始化成功")
    except Exception as e:
        print(f"✗ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 测试 4: 认证服务
    try:
        print("\n[4] 测试认证服务...")
        from services.auth_service import get_password_hash, verify_password
        test_password = "test123"
        hashed = get_password_hash(test_password)
        if verify_password(test_password, hashed):
            print("✓ 密码哈希和验证测试成功")
        else:
            print("✗ 密码验证失败")
            return False
    except Exception as e:
        print(f"✗ 认证服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 测试 5: 数据库操作
    try:
        print("\n[5] 测试数据库操作...")
        from database import get_db
        from models.user import User
        db = next(get_db())
        # 测试查询
        user_count = db.query(User).count()
        print(f"✓ 数据库查询成功（当前用户数: {user_count}）")
        db.close()
    except Exception as e:
        print(f"✗ 数据库操作失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 50)
    print("✓ 所有测试通过！")
    print("=" * 50)
    return True

if __name__ == "__main__":
    success = test_setup()
    sys.exit(0 if success else 1)

