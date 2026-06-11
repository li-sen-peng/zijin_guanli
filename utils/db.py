import sqlite3
import os
import sys
from datetime import datetime
from decimal import Decimal

def _get_app_dir():
    """获取应用程序所在目录，兼容PyInstaller打包和源码运行"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(__file__))

APP_DIR = _get_app_dir()
DB_PATH = os.path.join(APP_DIR, 'data', 'fund.db')

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_account (
            account_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            available_balance DECIMAL(18,4) NOT NULL DEFAULT 0,
            frozen_balance DECIMAL(18,4) NOT NULL DEFAULT 0,
            total_assets DECIMAL(18,4) NOT NULL DEFAULT 0,
            currency TEXT NOT NULL DEFAULT 'CNY',
            status TEXT NOT NULL DEFAULT 'ACTIVE',
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_transaction (
            transaction_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            type TEXT NOT NULL,
            amount DECIMAL(18,4) NOT NULL,
            balance_before DECIMAL(18,4) NOT NULL,
            balance_after DECIMAL(18,4) NOT NULL,
            related_order_id TEXT,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            stock_code TEXT,
            stock_name TEXT,
            short_name TEXT,
            price TEXT,
            quantity TEXT,
            business_name TEXT,
            remaining_balance TEXT,
            shareholder_code TEXT,
            currency TEXT,
            remark TEXT,
            FOREIGN KEY (account_id) REFERENCES fund_account(account_id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS risk_config (
            user_id TEXT PRIMARY KEY,
            daily_withdraw_limit DECIMAL(18,4) NOT NULL DEFAULT 100000,
            single_withdraw_limit DECIMAL(18,4) NOT NULL DEFAULT 50000,
            max_position_ratio DECIMAL(5,4) NOT NULL DEFAULT 0.3,
            max_risk_ratio DECIMAL(5,4) NOT NULL DEFAULT 0.8,
            enabled BOOLEAN NOT NULL DEFAULT 1
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_holding (
            holding_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            stock_code TEXT NOT NULL,
            stock_name TEXT NOT NULL,
            short_name TEXT,
            quantity DECIMAL(18,4) NOT NULL DEFAULT 0,
            sellable_quantity DECIMAL(18,4) NOT NULL DEFAULT 0,
            today_buy_quantity DECIMAL(18,4) NOT NULL DEFAULT 0,
            today_sell_quantity DECIMAL(18,4) NOT NULL DEFAULT 0,
            cost_price DECIMAL(18,4) NOT NULL DEFAULT 0,
            current_price DECIMAL(18,4) NOT NULL DEFAULT 0,
            market_value DECIMAL(18,4) NOT NULL DEFAULT 0,
            profit_loss DECIMAL(18,4) NOT NULL DEFAULT 0,
            profit_ratio DECIMAL(10,4) NOT NULL DEFAULT 0,
            position_ratio DECIMAL(10,4) NOT NULL DEFAULT 0,
            shareholder_code TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES fund_account(account_id),
            UNIQUE(account_id, stock_code)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_recycle_bin (
            recycle_id TEXT PRIMARY KEY,
            transaction_id TEXT NOT NULL,
            account_id TEXT NOT NULL,
            type TEXT NOT NULL,
            amount DECIMAL(18,4) NOT NULL,
            balance_before DECIMAL(18,4) NOT NULL,
            balance_after DECIMAL(18,4) NOT NULL,
            related_order_id TEXT,
            description TEXT,
            status TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL,
            deleted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            stock_code TEXT,
            stock_name TEXT,
            short_name TEXT,
            price TEXT,
            quantity TEXT,
            business_name TEXT,
            remaining_balance TEXT,
            shareholder_code TEXT,
            currency TEXT,
            remark TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_plan (
            user_id TEXT PRIMARY KEY,
            initial_fund DECIMAL(18,4) NOT NULL DEFAULT 100000,
            year INTEGER NOT NULL DEFAULT 0,
            yearly_max_loss DECIMAL(5,2) NOT NULL DEFAULT 20,
            halfyear_first DECIMAL(5,2) NOT NULL DEFAULT 12,
            halfyear_second DECIMAL(5,2) NOT NULL DEFAULT 8,
            quarter_q1 DECIMAL(5,2) NOT NULL DEFAULT 7,
            quarter_q2 DECIMAL(5,2) NOT NULL DEFAULT 5,
            quarter_q3 DECIMAL(5,2) NOT NULL DEFAULT 5,
            quarter_q4 DECIMAL(5,2) NOT NULL DEFAULT 3,
            month_1 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_2 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_3 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_4 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_5 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_6 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_7 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_8 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_9 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_10 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_11 DECIMAL(5,2) NOT NULL DEFAULT 0,
            month_12 DECIMAL(5,2) NOT NULL DEFAULT 0,
            day_settings TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_trade_record (
            record_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            account_id TEXT,
            trade_date TEXT NOT NULL,
            trade_time TEXT,
            stock_code TEXT,
            stock_name TEXT,
            short_name TEXT,
            trade_direction TEXT,
            trade_price DECIMAL(18,4) DEFAULT 0,
            trade_quantity DECIMAL(18,4) DEFAULT 0,
            trade_amount DECIMAL(18,4) DEFAULT 0,
            trade_no TEXT,
            order_no TEXT,
            shareholder_code TEXT,
            remark TEXT,
            profit_loss DECIMAL(18,4) DEFAULT 0,
            unique_key TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES fund_account(account_id)
        )
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_fund_trade_record_user_date 
        ON fund_trade_record(user_id, trade_date)
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fund_actual_profit (
            profit_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            year INTEGER NOT NULL,
            period_type TEXT NOT NULL,
            period_key TEXT NOT NULL,
            profit_amount DECIMAL(18,4) NOT NULL DEFAULT 0,
            source TEXT NOT NULL DEFAULT 'manual',
            remark TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, year, period_type, period_key)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_connection():
    init_db()
    return sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)

def execute_query(sql, params=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        conn.commit()
        return cursor
    finally:
        conn.close()

def fetch_one(sql, params=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        return cursor.fetchone()
    finally:
        conn.close()

def fetch_all(sql, params=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        return cursor.fetchall()
    finally:
        conn.close()

def execute_in_transaction(sql_statements):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        conn.execute('BEGIN')
        for sql, params in sql_statements:
            cursor.execute(sql, params)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()