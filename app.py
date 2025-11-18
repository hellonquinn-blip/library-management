import psycopg2.extras
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_db_connection

app = Flask(__name__)
app.secret_key = 'your_secret_key' # 用于flash消息加密

# 主页路由
@app.route('/')
def index():
    return render_template('index.html')

# --- 图书管理 ---
@app.route('/books')
def list_books():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    search_query = request.args.get('search', '')
    
    sql = """
        SELECT b.id, b.title, b.isbn, b.stock, a.name as author_name, p.name as publisher_name
        FROM book b
        LEFT JOIN author a ON b.author_id = a.id
        LEFT JOIN publisher p ON b.publisher_id = p.id
    """
    if search_query:
        sql += " WHERE b.title ILIKE %s OR a.name ILIKE %s"
        cur.execute(sql, (f'%{search_query}%', f'%{search_query}%'))
    else:
        cur.execute(sql)
        
    books = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('books.html', books=books, search_query=search_query)

@app.route('/books/new', methods=['GET', 'POST'])
def new_book():
    if request.method == 'POST':
        # 从表单获取数据并插入数据库
        title = request.form['title']
        isbn = request.form['isbn']
        stock = request.form['stock']
        author_id = request.form['author_id']
        publisher_id = request.form['publisher_id']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO book (title, isbn, stock, author_id, publisher_id) VALUES (%s, %s, %s, %s, %s)",
            (title, isbn, stock, author_id, publisher_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        flash('新书添加成功!', 'success')
        return redirect(url_for('list_books'))

    # GET请求时，获取作者和出版社列表用于表单下拉选择
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("SELECT * FROM author ORDER BY name")
    authors = cur.fetchall()
    cur.execute("SELECT * FROM publisher ORDER BY name")
    publishers = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('book_form.html', authors=authors, publishers=publishers, action='new')

@app.route('/books/delete/<int:id>', methods=['POST'])
def delete_book(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM book WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    flash('图书删除成功!', 'success')
    return redirect(url_for('list_books'))

# --- 其他实体的简单管理 (作者，出版社，用户) ---
# 为了代码简洁，这里只提供列表和添加功能，你可以模仿图书管理来添加编辑和删除
def create_generic_routes(entity_name, template_name, columns):
    # @app.route(f'/{entity_name}', methods=['GET', 'POST'])
    def manage_entity():
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        if request.method == 'POST':
            values = [request.form[col] for col in columns]
            placeholders = ', '.join(['%s'] * len(columns))
            cols_str = ', '.join(columns)
            cur.execute(f"INSERT INTO {entity_name} ({cols_str}) VALUES ({placeholders})", values)
            conn.commit()
            flash(f'{entity_name.replace("_", " ").title()} 添加成功!', 'success')
            return redirect(url_for(f'manage_{entity_name}'))

        cur.execute(f"SELECT * FROM {entity_name} ORDER BY name")
        items = cur.fetchall()
        cur.close()
        conn.close()
        return render_template(template_name, items=items, entity_name=entity_name, columns=columns)
    
    # 动态创建函数名以避免覆盖
    manage_entity.__name__ = f'manage_{entity_name}'
    app.add_url_rule(f'/{entity_name}', view_func=manage_entity, methods=['GET', 'POST'])

create_generic_routes('author', 'authors.html', ['name', 'biography'])
create_generic_routes('publisher', 'publishers.html', ['name', 'address'])
create_generic_routes('app_user', 'users.html', ['name', 'phone'])


# --- 借阅管理 ---
@app.route('/records')
def list_records():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    # 查询所有借阅记录，并包含图书和用户的信息
    cur.execute("""
        SELECT r.id, b.title, u.name, r.borrow_date, r.return_date
        FROM borrow_record r
        JOIN book b ON r.book_id = b.id
        JOIN app_user u ON r.user_id = u.id
        ORDER BY r.borrow_date DESC
    """)
    records = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('records.html', records=records)

@app.route('/borrow', methods=['POST'])
def borrow_book():
    book_id = request.form['book_id']
    user_id = request.form['user_id']
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    
    # 1. 检查库存
    cur.execute("SELECT stock FROM book WHERE id = %s", (book_id,))
    book = cur.fetchone()
    if book and book['stock'] > 0:
        # 2. 库存减一
        cur.execute("UPDATE book SET stock = stock - 1 WHERE id = %s", (book_id,))
        # 3. 添加借阅记录
        cur.execute(
            "INSERT INTO borrow_record (book_id, user_id, borrow_date) VALUES (%s, %s, CURRENT_DATE)",
            (book_id, user_id)
        )
        conn.commit()
        flash('借书成功!', 'success')
    else:
        flash('借书失败，库存不足!', 'danger')
        
    cur.close()
    conn.close()
    return redirect(url_for('list_books'))


@app.route('/return/<int:record_id>', methods=['POST'])
def return_book(record_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    
    # 1. 找到对应的借阅记录，获取book_id
    cur.execute("SELECT book_id FROM borrow_record WHERE id = %s AND return_date IS NULL", (record_id,))
    record = cur.fetchone()
    
    if record:
        # 2. 更新归还日期
        cur.execute("UPDATE borrow_record SET return_date = CURRENT_DATE WHERE id = %s", (record_id,))
        # 3. 对应图书库存加一
        cur.execute("UPDATE book SET stock = stock + 1 WHERE id = %s", (record['book_id'],))
        conn.commit()
        flash('还书成功!', 'success')
    else:
        flash('操作失败，该记录不存在或已归还!', 'danger')

    cur.close()
    conn.close()
    return redirect(url_for('list_records'))

# 运行Flask应用
if __name__ == '__main__':
    app.run(debug=True) 

