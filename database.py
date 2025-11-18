import psycopg2

# --- !!! 修改这里 !!! ---
# --- 请根据你自己的openGauss数据库设置来填写 ---
# database.py 文件
DB_CONFIG = {
    'database': 'mylibrary',          # <-- 改成新的数据库名
    'user': 'library_app_user',   # <-- 改成新的用户名
    'password': 'AppUser_Pass_2025!', # <-- 改成新用户的新密码
    'host': 'localhost',
    'port': '5432'
}
# -----------------------------

def get_db_connection():
    """建立数据库连接"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.OperationalError as e:
        print(f"数据库连接失败: {e}")
        return None