import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'data', 'fund.db')

def analyze_database():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=== 数据库表结构分析 ===\n")
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        print(f"表名: {table_name}")
        
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        print("字段:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"记录数: {count}")
        
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
            rows = cursor.fetchall()
            print("示例数据:")
            for row in rows:
                print(f"  {row}")
        
        print()
    
    cursor.execute("""
        SELECT COUNT(*) FROM fund_transaction;
    """)
    trans_count = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT COUNT(*) FROM fund_trade_record;
    """)
    trade_count = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT SUM(CASE WHEN type='DEPOSIT' THEN amount ELSE 0 END) as deposit_total,
               SUM(CASE WHEN type='WITHDRAWAL' THEN amount ELSE 0 END) as withdrawal_total
        FROM fund_transaction;
    """)
    flow_data = cursor.fetchone()
    
    cursor.execute("""
        SELECT SUM(CASE WHEN trade_direction='买入' THEN trade_amount ELSE 0 END) as buy_total,
               SUM(CASE WHEN trade_direction='卖出' THEN trade_amount ELSE 0 END) as sell_total
        FROM fund_trade_record;
    """)
    trade_data = cursor.fetchone()
    
    print("=== 统计方案设计 ===\n")
    print("1. 资金流水统计:")
    print(f"   - 总记录数: {trans_count}")
    print(f"   - 入金总额: {flow_data[0] or 0:.2f}")
    print(f"   - 出金总额: {flow_data[1] or 0:.2f}")
    print(f"   - 净资金变化: {(flow_data[0] or 0) - (flow_data[1] or 0):.2f}")
    
    print("\n2. 历史成交统计:")
    print(f"   - 总交易记录数: {trade_count}")
    print(f"   - 买入总额: {trade_data[0] or 0:.2f}")
    print(f"   - 卖出总额: {trade_data[1] or 0:.2f}")
    
    cursor.execute("""
        SELECT stock_name, SUM(trade_amount) as total_amount, COUNT(*) as trade_count
        FROM fund_trade_record
        GROUP BY stock_name
        ORDER BY total_amount DESC
        LIMIT 10;
    """)
    stock_stats = cursor.fetchall()
    
    print("\n3. 股票交易统计（按金额）:")
    for stock in stock_stats:
        print(f"   - {stock[0]}: {stock[1]:.2f} ({stock[2]}笔)")
    
    cursor.execute("""
        SELECT stock_name, SUM(trade_quantity) as total_quantity
        FROM fund_trade_record
        WHERE trade_direction='买入'
        GROUP BY stock_name
        ORDER BY total_quantity DESC
        LIMIT 5;
    """)
    holdings = cursor.fetchall()
    
    print("\n4. 持仓统计（买入数量）:")
    for stock in holdings:
        print(f"   - {stock[0]}: {stock[1]:.0f}股")
    
    conn.close()

if __name__ == '__main__':
    analyze_database()