# database/db_manager.py
"""数据库管理器（简化版）"""
import sqlite3
import os

# 数据库默认存放在项目根目录
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "devices.db")


class DatabaseManager:
    """设备数据库管理"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
        self.connection = None
        self._ensure_db_dir()
    
    def _ensure_db_dir(self):
        """确保数据库目录存在"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def connect(self):
        """连接数据库并初始化表"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._init_tables()
        return self.connection
    
    def _init_tables(self):
        """初始化数据库表"""
        cursor = self.connection.cursor()
        
        # 设备表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                ip TEXT,
                type TEXT DEFAULT '交换机',
                brand TEXT,
                location TEXT,
                status TEXT DEFAULT '在线',
                remark TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        ''')
        
        self.connection.commit()
    
    def disconnect(self):
        """断开数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def get_all_devices(self):
        """获取所有设备"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM devices ORDER BY id DESC")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_device(self, device_id):
        """获取单个设备"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM devices WHERE id=?", (device_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def add_device(self, device_data):
        """添加设备"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO devices (name, ip, type, brand, location, status, remark)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            device_data.get('name', ''),
            device_data.get('ip', ''),
            device_data.get('type', '交换机'),
            device_data.get('brand', ''),
            device_data.get('location', ''),
            device_data.get('status', '在线'),
            device_data.get('remark', '')
        ))
        self.connection.commit()
        return cursor.lastrowid
    
    def update_device(self, device_id, device_data):
        """更新设备"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE devices SET name=?, ip=?, type=?, brand=?, location=?, status=?, remark=?,
            updated_at=datetime('now', 'localtime')
            WHERE id=?
        ''', (
            device_data.get('name', ''),
            device_data.get('ip', ''),
            device_data.get('type', ''),
            device_data.get('brand', ''),
            device_data.get('location', ''),
            device_data.get('status', ''),
            device_data.get('remark', ''),
            device_id
        ))
        self.connection.commit()
    
    def delete_device(self, device_id):
        """删除设备"""
        if not self.connection:
            self.connect()
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM devices WHERE id=?", (device_id,))
        self.connection.commit()