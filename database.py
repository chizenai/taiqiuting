import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'billiards.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'clerk',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建球台表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number INTEGER UNIQUE NOT NULL,
            status TEXT NOT NULL DEFAULT 'available',
            hourly_rate REAL NOT NULL DEFAULT 18.0,
            is_enabled BOOLEAN NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建商品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建会员表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE,
            balance REAL NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建订单表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_id INTEGER NOT NULL,
            member_id INTEGER,
            start_time TIMESTAMP NOT NULL,
            end_time TIMESTAMP,
            table_fee REAL DEFAULT 0,
            product_fee REAL DEFAULT 0,
            total_fee REAL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (table_id) REFERENCES tables (id),
            FOREIGN KEY (member_id) REFERENCES members (id)
        )
    ''')
    
    # 创建订单商品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            total REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # 创建储值记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recharge_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            operator_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members (id),
            FOREIGN KEY (operator_id) REFERENCES users (id)
        )
    ''')
    
    # 插入默认用户
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        ''', ('admin', generate_password_hash('admin123'), 'manager'))
        
        cursor.execute('''
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        ''', ('clerk', generate_password_hash('123456'), 'clerk'))
    
    # 插入默认球台（10张）
    cursor.execute('SELECT COUNT(*) FROM tables')
    if cursor.fetchone()[0] == 0:
        for i in range(1, 11):
            cursor.execute('''
                INSERT INTO tables (table_number, hourly_rate)
                VALUES (?, ?)
            ''', (i, 18.0))
    
    # 插入默认商品
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        default_products = [
            ('矿泉水', 3.0, 100, '饮料'),
            ('可乐', 5.0, 100, '饮料'),
            ('雪碧', 5.0, 100, '饮料'),
            ('红牛', 8.0, 50, '饮料'),
            ('薯片', 10.0, 50, '零食'),
            ('瓜子', 8.0, 50, '零食'),
            ('烟', 25.0, 30, '其他'),
            ('打火机', 2.0, 100, '其他'),
        ]
        cursor.executemany('''
            INSERT INTO products (name, price, stock, category)
            VALUES (?, ?, ?, ?)
        ''', default_products)
    
    conn.commit()
    conn.close()

def calculate_table_fee(start_time, end_time, hourly_rate=18.0):
    if end_time is None:
        end_time = datetime.now()
    
    if isinstance(start_time, str):
        start_time = datetime.fromisoformat(start_time)
    if isinstance(end_time, str):
        end_time = datetime.fromisoformat(end_time)
    
    duration_minutes = (end_time - start_time).total_seconds() / 60
    
    if duration_minutes < 30:
        return hourly_rate / 2
    else:
        hours = duration_minutes / 60
        full_hours = int(hours)
        remaining = hours - full_hours
        
        if remaining > 0:
            if remaining < 0.5:
                return full_hours * hourly_rate + (hourly_rate / 2)
            else:
                return (full_hours + 1) * hourly_rate
        else:
            return full_hours * hourly_rate

def verify_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password'], password):
        return dict(user)
    return None

def get_all_tables():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT t.*, o.id as order_id, o.start_time, o.member_id
        FROM tables t
        LEFT JOIN orders o ON t.id = o.table_id AND o.status = 'active'
        ORDER BY t.table_number
    ''')
    tables = cursor.fetchall()
    conn.close()
    return [dict(table) for table in tables]

def get_table_by_id(table_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT t.*, o.id as order_id, o.start_time, o.member_id
        FROM tables t
        LEFT JOIN orders o ON t.id = o.table_id AND o.status = 'active'
        WHERE t.id = ?
    ''', (table_id,))
    table = cursor.fetchone()
    conn.close()
    return dict(table) if table else None

def get_all_products():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY category, name')
    products = cursor.fetchall()
    conn.close()
    return [dict(product) for product in products]

def get_all_members():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members ORDER BY name')
    members = cursor.fetchall()
    conn.close()
    return [dict(member) for member in members]

def get_member_by_id(member_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members WHERE id = ?', (member_id,))
    member = cursor.fetchone()
    conn.close()
    return dict(member) if member else None

def get_member_by_phone(phone):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members WHERE phone = ?', (phone,))
    member = cursor.fetchone()
    conn.close()
    return dict(member) if member else None

def create_member(name, phone, balance=0):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO members (name, phone, balance)
        VALUES (?, ?, ?)
    ''', (name, phone, balance))
    member_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return member_id

def update_member_balance(member_id, amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE members SET balance = balance + ? WHERE id = ?
    ''', (amount, member_id))
    conn.commit()
    conn.close()

def add_recharge_record(member_id, amount, operator_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO recharge_records (member_id, amount, operator_id)
        VALUES (?, ?, ?)
    ''', (member_id, amount, operator_id))
    conn.commit()
    conn.close()

def create_order(table_id, member_id=None, start_time=None):
    if start_time is None:
        start_time = datetime.now().isoformat()
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (table_id, member_id, start_time, status)
        VALUES (?, ?, ?, 'active')
    ''', (table_id, member_id, start_time))
    order_id = cursor.lastrowid
    
    cursor.execute('''
        UPDATE tables SET status = 'in_use' WHERE id = ?
    ''', (table_id,))
    
    conn.commit()
    conn.close()
    return order_id

def get_order_by_id(order_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT o.*, t.table_number, m.name as member_name, m.phone as member_phone, m.balance as member_balance
        FROM orders o
        JOIN tables t ON o.table_id = t.id
        LEFT JOIN members m ON o.member_id = m.id
        WHERE o.id = ?
    ''', (order_id,))
    order = cursor.fetchone()
    conn.close()
    return dict(order) if order else None

def get_order_products(order_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT op.*, p.name as product_name
        FROM order_products op
        JOIN products p ON op.product_id = p.id
        WHERE op.order_id = ?
    ''', (order_id,))
    products = cursor.fetchall()
    conn.close()
    return [dict(product) for product in products]

def add_order_product(order_id, product_id, quantity):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT price FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    if not product:
        conn.close()
        return False
    
    price = product['price']
    total = price * quantity
    
    cursor.execute('''
        INSERT INTO order_products (order_id, product_id, quantity, price, total)
        VALUES (?, ?, ?, ?, ?)
    ''', (order_id, product_id, quantity, price, total))
    
    cursor.execute('''
        UPDATE products SET stock = stock - ? WHERE id = ?
    ''', (quantity, product_id))
    
    cursor.execute('''
        UPDATE orders SET product_fee = product_fee + ? WHERE id = ?
    ''', (total, order_id))
    
    conn.commit()
    conn.close()
    return True

def close_order(order_id, use_member_balance=False):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
    order = cursor.fetchone()
    
    if not order or order['status'] != 'active':
        conn.close()
        return False
    
    end_time = datetime.now().isoformat()
    
    cursor.execute('SELECT hourly_rate FROM tables WHERE id = ?', (order['table_id'],))
    table = cursor.fetchone()
    hourly_rate = table['hourly_rate']
    
    table_fee = calculate_table_fee(order['start_time'], end_time, hourly_rate)
    
    cursor.execute('SELECT SUM(total) as total FROM order_products WHERE order_id = ?', (order_id,))
    product_fee = cursor.fetchone()['total'] or 0
    
    total_fee = table_fee + product_fee
    
    if use_member_balance and order['member_id']:
        cursor.execute('SELECT balance FROM members WHERE id = ?', (order['member_id'],))
        member = cursor.fetchone()
        if member and member['balance'] >= total_fee:
            cursor.execute('''
                UPDATE members SET balance = balance - ? WHERE id = ?
            ''', (total_fee, order['member_id']))
    
    cursor.execute('''
        UPDATE orders 
        SET end_time = ?, table_fee = ?, product_fee = ?, total_fee = ?, status = 'closed'
        WHERE id = ?
    ''', (end_time, table_fee, product_fee, total_fee, order_id))
    
    cursor.execute('''
        UPDATE tables SET status = 'available' WHERE id = ?
    ''', (order['table_id'],))
    
    conn.commit()
    conn.close()
    return True

def update_table_status(table_id, is_enabled):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tables SET is_enabled = ? WHERE id = ?
    ''', (is_enabled, table_id))
    conn.commit()
    conn.close()

def update_product_stock(product_id, quantity):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE products SET stock = stock + ? WHERE id = ?
    ''', (quantity, product_id))
    conn.commit()
    conn.close()

def add_product(name, price, stock=0, category=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO products (name, price, stock, category)
        VALUES (?, ?, ?, ?)
    ''', (name, price, stock, category))
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return product_id

def get_sales_report(start_date=None, end_date=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT 
            COUNT(*) as total_orders,
            SUM(table_fee) as total_table_fee,
            SUM(product_fee) as total_product_fee,
            SUM(total_fee) as total_income
        FROM orders
        WHERE status = 'closed'
    '''
    params = []
    
    if start_date:
        query += ' AND DATE(created_at) >= ?'
        params.append(start_date)
    if end_date:
        query += ' AND DATE(created_at) <= ?'
        params.append(end_date)
    
    cursor.execute(query, params)
    report = cursor.fetchone()
    conn.close()
    return dict(report) if report else None

def get_popular_products(start_date=None, end_date=None, limit=10):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT 
            p.name,
            SUM(op.quantity) as total_quantity,
            SUM(op.total) as total_amount
        FROM order_products op
        JOIN products p ON op.product_id = p.id
        JOIN orders o ON op.order_id = o.id
        WHERE o.status = 'closed'
    '''
    params = []
    
    if start_date:
        query += ' AND DATE(o.created_at) >= ?'
        params.append(start_date)
    if end_date:
        query += ' AND DATE(o.created_at) <= ?'
        params.append(end_date)
    
    query += '''
        GROUP BY p.id, p.name
        ORDER BY total_quantity DESC
        LIMIT ?
    '''
    params.append(limit)
    
    cursor.execute(query, params)
    products = cursor.fetchall()
    conn.close()
    return [dict(product) for product in products]
