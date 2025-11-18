-- 删除已存在的表，防止重复创建时出错
DROP TABLE IF EXISTS borrow_record;
DROP TABLE IF EXISTS book;
DROP TABLE IF EXISTS author;
DROP TABLE IF EXISTS publisher;
DROP TABLE IF EXISTS app_user;

-- 1. 作者表 (Author)
CREATE TABLE author (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    biography TEXT
);

-- 2. 出版社表 (Publisher)
CREATE TABLE publisher (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    address VARCHAR(255)
);

-- 3. 用户/朋友表 (AppUser)
CREATE TABLE app_user (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) UNIQUE
);

-- 4. 图书表 (Book)
CREATE TABLE book (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    isbn VARCHAR(20) UNIQUE,
    stock INT DEFAULT 1 CHECK (stock >= 0), -- 库存不能为负数
    author_id INT,
    publisher_id INT,
    FOREIGN KEY (author_id) REFERENCES author(id) ON DELETE SET NULL,
    FOREIGN KEY (publisher_id) REFERENCES publisher(id) ON DELETE SET NULL
);

-- 5. 借阅记录表 (BorrowRecord)
CREATE TABLE borrow_record (
    id SERIAL PRIMARY KEY,
    book_id INT NOT NULL,
    user_id INT NOT NULL,
    borrow_date DATE NOT NULL DEFAULT CURRENT_DATE,
    return_date DATE, -- 为NULL表示还未归还
    FOREIGN KEY (book_id) REFERENCES book(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES app_user(id) ON DELETE CASCADE
);