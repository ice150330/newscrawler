"""
MySQL数据库初始化脚本
创建数据库和必要的表结构
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import pymysql
from config.settings import Config


def create_database():
    """创建MySQL数据库"""
    print("=" * 50)
    print("MySQL数据库初始化")
    print("=" * 50)

    # 获取配置
    db_config = Config.DATABASE
    host = db_config.MYSQL_HOST
    port = db_config.MYSQL_PORT
    user = db_config.MYSQL_USER
    password = db_config.MYSQL_PASSWORD
    db_name = db_config.MYSQL_DB

    print(f"[INFO] 连接信息:")
    print(f"  主机: {host}")
    print(f"  端口: {port}")
    print(f"  用户: {user}")
    print(f"  数据库: {db_name}")
    print("-" * 50)

    try:
        # 连接MySQL服务器（不指定数据库）
        print("[1/3] 连接MySQL服务器...")
        connection = pymysql.connect(
            host=host, port=port, user=user, password=password, charset="utf8mb4"
        )

        with connection.cursor() as cursor:
            # 检查数据库是否存在
            cursor.execute(f"SHOW DATABASES LIKE '{db_name}'")
            result = cursor.fetchone()

            if result:
                print(f"[OK] 数据库 '{db_name}' 已存在")
            else:
                # 创建数据库
                print(f"[2/3] 创建数据库 '{db_name}'...")
                cursor.execute(
                    f"CREATE DATABASE {db_name} "
                    f"DEFAULT CHARACTER SET utf8mb4 "
                    f"DEFAULT COLLATE utf8mb4_unicode_ci"
                )
                connection.commit()
                print(f"[OK] 数据库 '{db_name}' 创建成功")

        connection.close()
        print("[OK] MySQL连接关闭")

        # 初始化数据库表结构
        print("[3/3] 初始化数据库表结构...")
        from database.models import init_database

        init_database()

        print("=" * 50)
        print("[SUCCESS] MySQL数据库初始化完成！")
        print("=" * 50)
        print(f"\n数据库连接URL:")
        print(f"mysql+pymysql://{user}:***@{host}:{port}/{db_name}?charset=utf8mb4")
        print("\n下一步:")
        print("1. 运行 'python run.py' 启动后端服务")
        print("2. 访问 http://localhost:8000/docs 查看API文档")

    except pymysql.Error as e:
        print(f"[ERROR] MySQL错误: {e}")
        print("\n可能的原因:")
        print("1. MySQL服务未启动")
        print("2. 用户名或密码错误")
        print("3. MySQL未安装或端口不正确")
        print("\n解决方法:")
        print("- Windows: net start mysql")
        print("- Linux/Mac: sudo systemctl start mysql")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] 初始化失败: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    create_database()
