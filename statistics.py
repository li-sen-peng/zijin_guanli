import sqlite3
import os
import sys
from decimal import Decimal

def _get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(__file__))

db_path = os.path.join(_get_app_dir(), 'data', 'fund.db')

class FundStatistics:
    def __init__(self):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
    
    def close(self):
        self.conn.close()
    
    def get_fund_flow_statistics(self):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_count,
                SUM(CASE WHEN type='DEPOSIT' THEN amount ELSE 0 END) as deposit_total,
                SUM(CASE WHEN type='WITHDRAW' THEN amount ELSE 0 END) as withdraw_total,
                SUM(CASE WHEN type='TRANSFER' THEN amount ELSE 0 END) as transfer_total
            FROM fund_transaction;
        """)
        result = cursor.fetchone()
        
        cursor.execute("""
            SELECT strftime('%Y-%m', created_at) as month,
                   SUM(CASE WHEN type='DEPOSIT' THEN amount ELSE 0 END) as deposit,
                   SUM(CASE WHEN type='WITHDRAW' THEN amount ELSE 0 END) as withdraw
            FROM fund_transaction
            GROUP BY month
            ORDER BY month;
        """)
        monthly_data = cursor.fetchall()
        
        return {
            'total_count': result['total_count'],
            'deposit_total': Decimal(str(result['deposit_total'] or 0)),
            'withdraw_total': Decimal(str(result['withdraw_total'] or 0)),
            'transfer_total': Decimal(str(result['transfer_total'] or 0)),
            'net_change': Decimal(str(result['deposit_total'] or 0)) - Decimal(str(result['withdraw_total'] or 0)),
            'monthly_data': [{
                'month': row['month'],
                'deposit': Decimal(str(row['deposit'] or 0)),
                'withdraw': Decimal(str(row['withdraw'] or 0))
            } for row in monthly_data]
        }
    
    def get_bond_statistics(self):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_trades,
                SUM(trade_amount) as total_amount
            FROM fund_trade_record
            WHERE stock_name LIKE 'R-%' OR stock_name LIKE 'Ｒ-%' OR stock_name LIKE 'GC%';
        """)
        result = cursor.fetchone()
        
        cursor.execute("""
            SELECT stock_name, 
                   COUNT(*) as trade_count,
                   SUM(trade_amount) as total_amount
            FROM fund_trade_record
            WHERE stock_name LIKE 'R-%' OR stock_name LIKE 'Ｒ-%' OR stock_name LIKE 'GC%'
            GROUP BY stock_name
            ORDER BY total_amount DESC;
        """)
        bond_details = cursor.fetchall()
        
        cursor.execute("""
            SELECT trade_date, remark, trade_amount
            FROM fund_trade_record
            WHERE (stock_name LIKE 'R-%' OR stock_name LIKE 'Ｒ-%' OR stock_name LIKE 'GC%')
              AND remark LIKE '%融券购回:%'
            ORDER BY trade_date;
        """)
        interest_records = cursor.fetchall()
        
        total_interest = Decimal('0')
        daily_interest = {}
        for row in interest_records:
            remark = row['remark']
            if '融券购回:' in remark:
                try:
                    interest_str = remark.split('融券购回:')[1].split('实际占款')[0].strip()
                    interest = Decimal(interest_str)
                    total_interest += interest
                    date = row['trade_date']
                    if date not in daily_interest:
                        daily_interest[date] = Decimal('0')
                    daily_interest[date] += interest
                except:
                    pass
        
        daily_interest_list = [{'date': k, 'interest': v} for k, v in sorted(daily_interest.items())]
        
        return {
            'total_trades': result['total_trades'],
            'total_amount': Decimal(str(result['total_amount'] or 0)),
            'total_interest': total_interest,
            'bond_details': [{
                'stock_name': row['stock_name'],
                'trade_count': row['trade_count'],
                'total_amount': Decimal(str(row['total_amount'] or 0))
            } for row in bond_details],
            'daily_interest': daily_interest_list
        }
    
    def get_fund_statistics(self):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN trade_quantity > 0 THEN trade_quantity ELSE 0 END) as buy_total,
                SUM(CASE WHEN trade_quantity < 0 THEN ABS(trade_quantity) ELSE 0 END) as sell_total
            FROM fund_trade_record
            WHERE stock_name = '国金金腾通货币A';
        """)
        result = cursor.fetchone()
        
        return {
            'total_trades': result['total_trades'],
            'buy_total': Decimal(str(result['buy_total'] or 0)),
            'sell_total': Decimal(str(result['sell_total'] or 0)),
            'net_holding': Decimal(str(result['buy_total'] or 0)) - Decimal(str(result['sell_total'] or 0))
        }
    
    def get_stock_statistics(self):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN trade_direction='买入' THEN trade_amount ELSE 0 END) as buy_amount,
                SUM(CASE WHEN trade_direction='卖出' THEN trade_amount ELSE 0 END) as sell_amount
            FROM fund_trade_record
            WHERE stock_name NOT LIKE 'R-%' AND stock_name NOT LIKE 'Ｒ-%' 
              AND stock_name NOT LIKE 'GC%' AND stock_name != '国金金腾通货币A';
        """)
        result = cursor.fetchone()
        
        cursor.execute("""
            SELECT stock_name,
                   COUNT(*) as trade_count,
                   SUM(CASE WHEN trade_direction='买入' THEN trade_quantity ELSE 0 END) as total_buy,
                   SUM(CASE WHEN trade_direction='卖出' THEN trade_quantity ELSE 0 END) as total_sell
            FROM fund_trade_record
            WHERE stock_name NOT LIKE 'R-%' AND stock_name NOT LIKE 'Ｒ-%' 
              AND stock_name NOT LIKE 'GC%' AND stock_name != '国金金腾通货币A'
            GROUP BY stock_name
            ORDER BY trade_count DESC;
        """)
        stock_details = cursor.fetchall()
        
        return {
            'total_trades': result['total_trades'],
            'buy_amount': Decimal(str(result['buy_amount'] or 0)),
            'sell_amount': Decimal(str(result['sell_amount'] or 0)),
            'stock_details': [{
                'stock_name': row['stock_name'],
                'trade_count': row['trade_count'],
                'total_buy': Decimal(str(row['total_buy'] or 0)),
                'total_sell': Decimal(str(row['total_sell'] or 0))
            } for row in stock_details]
        }
    
    def get_comprehensive_statistics(self):
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT available_balance, total_assets
            FROM fund_account
            LIMIT 1;
        """)
        account = cursor.fetchone()
        
        flow_stats = self.get_fund_flow_statistics()
        bond_stats = self.get_bond_statistics()
        fund_stats = self.get_fund_statistics()
        stock_stats = self.get_stock_statistics()
        
        return {
            'account_balance': Decimal(str(account['available_balance'] or 0)) if account else Decimal('0'),
            'total_assets': Decimal(str(account['total_assets'] or 0)) if account else Decimal('0'),
            'fund_flow': flow_stats,
            'bond': bond_stats,
            'fund': fund_stats,
            'stock': stock_stats
        }

def print_statistics():
    stats = FundStatistics()
    
    try:
        print("=" * 60)
        print("          资金管理系统 - 统计报表")
        print("=" * 60)
        
        comprehensive = stats.get_comprehensive_statistics()
        
        print("\n【账户概览】")
        print(f"  可用余额: {comprehensive['account_balance']:,.2f}")
        print(f"  总资产:   {comprehensive['total_assets']:,.2f}")
        
        print("\n【资金流水统计】")
        flow = comprehensive['fund_flow']
        print(f"  总记录数:   {flow['total_count']}")
        print(f"  入金总额:   {flow['deposit_total']:,.2f}")
        print(f"  出金总额:   {flow['withdraw_total']:,.2f}")
        print(f"  转账总额:   {flow['transfer_total']:,.2f}")
        print(f"  净资金变化: {flow['net_change']:,.2f}")
        
        print("\n【国债统计】")
        bond = comprehensive['bond']
        print(f"  交易次数: {bond['total_trades']}")
        print(f"  交易金额: {bond['total_amount']:,.2f}")
        print(f"  利息收入: {bond['total_interest']:,.2f}")
        print("  国债明细:")
        for b in bond['bond_details']:
            print(f"    - {b['stock_name']}: {b['trade_count']}笔, 金额{b['total_amount']:,.2f}")
        
        print("\n【理财统计】")
        fund = comprehensive['fund']
        print(f"  交易次数:   {fund['total_trades']}")
        print(f"  申购总额:   {fund['buy_total']:,.2f}")
        print(f"  赎回总额:   {fund['sell_total']:,.2f}")
        print(f"  持仓余额:   {fund['net_holding']:,.2f}")
        
        print("\n【股票交易统计】")
        stock = comprehensive['stock']
        print(f"  交易次数: {stock['total_trades']}")
        print(f"  买入总额: {stock['buy_amount']:,.2f}")
        print(f"  卖出总额: {stock['sell_amount']:,.2f}")
        if stock['stock_details']:
            print("  股票明细:")
            for s in stock['stock_details']:
                print(f"    - {s['stock_name']}: {s['trade_count']}笔")
        
        print("\n" + "=" * 60)
        print("                   统计完成")
        print("=" * 60)
        
    finally:
        stats.close()

if __name__ == '__main__':
    print_statistics()