import psycopg2
from database import DB_CONFIG

def populate_database():
    """连接数据库并执行 data.sql 文件来填充初始数据"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("正在读取 data.sql 文件...")
        with open('data.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
            # 使用 execute() 执行整个SQL脚本
            cur.execute(sql_script)
        
        conn.commit()
        cur.close()
        conn.close()
        print("✅ 数据库初始数据填充成功！")
        print("现在你可以运行 `python app.py` 来启动项目了。")

    except psycopg2.OperationalError as e:
        print(f"❌ 数据库连接失败，请检查 `database.py`中的配置: {e}")
    except Exception as e:
        print(f"❌ 填充数据时发生错误: {e}")

if __name__ == '__main__':
    populate_database()