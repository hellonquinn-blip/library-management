import psycopg2
from database import DB_CONFIG

def initialize_database():
    """连接数据库并执行schema.sql文件来创建表"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        with open('schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
            cur.execute(sql_script)
        
        conn.commit()
        cur.close()
        conn.close()
        print("数据库初始化成功，所有数据表已创建。")
    except psycopg2.OperationalError as e:
        print(f"数据库连接失败，请检查 `database.py`中的配置: {e}")
    except Exception as e:
        print(f"初始化数据库时发生错误: {e}")

if __name__ == '__main__':
    initialize_database()