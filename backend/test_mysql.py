"""
MySQL连接测试脚本
验证数据库配置是否正确
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    import pymysql

    print("✓ PyMySQL 已安装")
except ImportError:
    print("✗ PyMySQL 未安装")
    print("请运行: pip install pymysql")
    sys.exit(1)

from config.settings import Config


def test_mysql_connection():
    """测试MySQL连接"""
    print("=" * 50)
    print("MySQL 连接测试")
    print("=" * 50)

    # 获取配置
    db_config = Config.DATABASE

    if db_config.DB_TYPE != "mysql":
        print("✗ 当前数据库类型不是 MySQL")
        print(f"当前类型: {db_config.DB_TYPE}")
        print("请修改 backend/config/settings.py 中的 DB_TYPE 为 'mysql'")
        return False

    print(f"\n配置信息:")
    print(f"  主机: {db_config.MYSQL_HOST}")
    print(f"  端口: {db_config.MYSQL_PORT}")
    print(f"  用户: {db_config.MYSQL_USER}")
    print(f"  数据库: {db_config.MYSQL_DB}")
    print(f"  密码: {'*' * len(db_config.MYSQL_PASSWORD)}")
    print("-" * 50)

    try:
        # 测试连接
        print("\n[1/3] 测试MySQL服务器连接...")
        connection = pymysql.connect(
            host=db_config.MYSQL_HOST,
            port=db_config.MYSQL_PORT,
            user=db_config.MYSQL_USER,
            password=db_config.MYSQL_PASSWORD,
            charset="utf8mb4",
        )
        print("✓ MySQL服务器连接成功")

        with connection.cursor() as cursor:
            # 检查数据库
            print("\n[2/3] 检查数据库...")
            cursor.execute(f"SHOW DATABASES LIKE '{db_config.MYSQL_DB}'")
            result = cursor.fetchone()

            if result:
                print(f"✓ 数据库 '{db_config.MYSQL_DB}' 已存在")

                # 检查表
                connection.select_db(db_config.MYSQL_DB)
                cursor.execute("SHOW TABLES")
                tables = cursor.fetchall()
                if tables:
                    print(f"✓ 找到 {len(tables)} 个表:")
                    for table in tables:
                        print(f"    - {table[0]}")
                else:
                    print("⚠ 数据库为空，需要初始化")
                    print("请运行: python init_mysql.py")
            else:
                print(f"⚠ 数据库 '{db_config.MYSQL_DB}' 不存在")
                print("请运行: python init_mysql.py")

        connection.close()
        print("\n[3/3] 测试ORM连接...")

        # 测试ORM连接
        from database.models import get_db_session

        session = get_db_session()

        if session:
            print("✓ ORM连接成功")
            session.close()
        else:
            print("✗ ORM连接失败")
            return False

        print("\n" + "=" * 50)
        print("✓ 所有测试通过！MySQL配置正确")
        print("=" * 50)
        return True

    except pymysql.Error as e:
        print(f"\n✗ MySQL连接失败: {e}")
        print("\n可能的原因:")
        print("1. MySQL服务未启动")
        print("2. 用户名或密码错误")
        print("3. MySQL未安装或端口不正确")
        print("\n解决方法:")
        print("- Windows: net start mysql")
        print("- Linux: sudo systemctl start mysql")
        print("- macOS: brew services start mysql")
        return False
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_mysql_connection()
    sys.exit(0 if success else 1)
