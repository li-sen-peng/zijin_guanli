import uuid
from utils.db import fetch_one, fetch_all, execute_query
from decimal import Decimal
from datetime import datetime


class FundTradeRecordRepository:

    @staticmethod
    def add_record(user_id, account_id='', trade_date='', trade_time='', stock_code='', stock_name='',
                   short_name='', trade_direction='', trade_price=0, trade_quantity=0,
                   trade_amount=0, trade_no='', order_no='', shareholder_code='', 
                   remark='', profit_loss=0, unique_key=''):
        record_id = str(uuid.uuid4())
        sql = '''
            INSERT INTO fund_trade_record 
            (record_id, user_id, account_id, trade_date, trade_time, stock_code, stock_name,
             short_name, trade_direction, trade_price, trade_quantity, trade_amount,
             trade_no, order_no, shareholder_code, remark, profit_loss, unique_key)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (record_id, user_id, account_id, trade_date, trade_time, stock_code, stock_name,
                  short_name, trade_direction, trade_price, trade_quantity, trade_amount,
                  trade_no, order_no, shareholder_code, remark, profit_loss, unique_key)
        execute_query(sql, params)
        return record_id

    @staticmethod
    def record_exists(account_id, unique_key):
        sql = '''
            SELECT COUNT(*) FROM fund_trade_record 
            WHERE account_id = ? AND unique_key = ?
        '''
        result = fetch_one(sql, (account_id, unique_key))
        return result[0] > 0 if result else False

    @staticmethod
    def get_records_by_user(user_id, account_id=None):
        sql = '''
            SELECT record_id, user_id, account_id, trade_date, trade_time, stock_code, stock_name,
                   short_name, trade_direction, trade_price, trade_quantity, trade_amount,
                   trade_no, order_no, shareholder_code, remark, profit_loss,
                   created_at, updated_at
            FROM fund_trade_record
            WHERE user_id = ?
        '''
        params = [user_id]
        
        if account_id:
            sql += ' AND account_id = ?'
            params.append(account_id)
        
        sql += ' ORDER BY trade_date DESC, trade_time DESC, created_at DESC'
        return fetch_all(sql, tuple(params))

    @staticmethod
    def get_records_by_date_range(user_id, start_date, end_date, account_id=None):
        sql = '''
            SELECT record_id, user_id, account_id, trade_date, trade_time, stock_code, stock_name,
                   short_name, trade_direction, trade_price, trade_quantity, trade_amount,
                   trade_no, order_no, shareholder_code, remark, profit_loss,
                   created_at, updated_at
            FROM fund_trade_record
            WHERE user_id = ? AND trade_date >= ? AND trade_date <= ?
        '''
        params = [user_id, start_date, end_date]
        
        if account_id:
            sql += ' AND account_id = ?'
            params.append(account_id)
        
        sql += ' ORDER BY trade_date DESC, trade_time DESC, created_at DESC'
        return fetch_all(sql, tuple(params))

    @staticmethod
    def get_record_by_id(record_id):
        sql = '''
            SELECT record_id, user_id, account_id, trade_date, trade_time, stock_code, stock_name,
                   short_name, trade_direction, trade_price, trade_quantity, trade_amount,
                   trade_no, order_no, shareholder_code, remark, profit_loss,
                   created_at, updated_at
            FROM fund_trade_record
            WHERE record_id = ?
        '''
        return fetch_one(sql, (record_id,))

    @staticmethod
    def update_record(record_id, **kwargs):
        record = FundTradeRecordRepository.get_record_by_id(record_id)
        if not record:
            return False

        fields = []
        params = []
        
        field_map = {
            'trade_date': 'trade_date',
            'trade_time': 'trade_time',
            'stock_code': 'stock_code',
            'stock_name': 'stock_name',
            'short_name': 'short_name',
            'trade_direction': 'trade_direction',
            'trade_price': 'trade_price',
            'trade_quantity': 'trade_quantity',
            'trade_amount': 'trade_amount',
            'trade_no': 'trade_no',
            'order_no': 'order_no',
            'shareholder_code': 'shareholder_code',
            'remark': 'remark',
            'profit_loss': 'profit_loss'
        }
        
        for key, db_field in field_map.items():
            if key in kwargs:
                fields.append(f"{db_field} = COALESCE(?, {db_field})")
                params.append(kwargs[key])
        
        if not fields:
            return False
        
        params.append(record_id)
        
        sql = f'''
            UPDATE fund_trade_record SET
                {', '.join(fields)},
                updated_at = CURRENT_TIMESTAMP
            WHERE record_id = ?
        '''
        execute_query(sql, params)
        return True

    @staticmethod
    def delete_record(record_id):
        sql = 'DELETE FROM fund_trade_record WHERE record_id = ?'
        execute_query(sql, (record_id,))
        return True

    @staticmethod
    def get_monthly_summary(user_id, year):
        sql = '''
            SELECT 
                CAST(strftime('%m', trade_date) AS INTEGER) as month,
                SUM(profit_loss) as total_profit_loss
            FROM fund_trade_record
            WHERE user_id = ? AND strftime('%Y', trade_date) = ?
            GROUP BY strftime('%m', trade_date)
            ORDER BY month
        '''
        return fetch_all(sql, (user_id, str(year)))

    @staticmethod
    def get_quarterly_summary(user_id, year):
        sql = '''
            SELECT 
                CAST(strftime('%m', trade_date) AS INTEGER) as month,
                SUM(profit_loss) as total_profit_loss
            FROM fund_trade_record
            WHERE user_id = ? AND strftime('%Y', trade_date) = ?
            GROUP BY strftime('%m', trade_date)
            ORDER BY month
        '''
        results = fetch_all(sql, (user_id, str(year)))
        
        quarters = {1: 0, 2: 0, 3: 0, 4: 0}
        for row in results:
            month = row[0]
            profit = row[1] or 0
            quarter = (month - 1) // 3 + 1
            quarters[quarter] += profit
        
        return [(q, Decimal(str(quarters[q]))) for q in range(1, 5)]

    @staticmethod
    def get_halfyear_summary(user_id, year):
        sql = '''
            SELECT 
                CAST(strftime('%m', trade_date) AS INTEGER) as month,
                SUM(profit_loss) as total_profit_loss
            FROM fund_trade_record
            WHERE user_id = ? AND strftime('%Y', trade_date) = ?
            GROUP BY strftime('%m', trade_date)
            ORDER BY month
        '''
        results = fetch_all(sql, (user_id, str(year)))
        
        halfyears = {1: 0, 2: 0}
        for row in results:
            month = row[0]
            profit = row[1] or 0
            halfyear = 1 if month <= 6 else 2
            halfyears[halfyear] += profit
        
        return [(h, Decimal(str(halfyears[h]))) for h in range(1, 3)]

    @staticmethod
    def get_yearly_summary(user_id, year):
        sql = '''
            SELECT 
                SUM(profit_loss) as total_profit_loss
            FROM fund_trade_record
            WHERE user_id = ? AND strftime('%Y', trade_date) = ?
        '''
        result = fetch_one(sql, (user_id, str(year)))
        return result[0] if result and result[0] else Decimal('0')

    @staticmethod
    def get_bond_summary(user_id, year=None):
        sql = '''
            SELECT trade_date, trade_time, trade_amount, remark
            FROM fund_trade_record
            WHERE user_id = ? AND stock_name LIKE ?
        '''
        
        params = [user_id, 'R-%']
        if year:
            sql += " AND strftime('%Y', trade_date) = ?"
            params.append(str(year))
        
        results = fetch_all(sql, params)
        
        total_income = Decimal('0')
        total_expense = Decimal('0')
        
        for row in results:
            trade_date = row[0]
            trade_time = row[1]
            trade_amount = row[2] or Decimal('0')
            remark = row[3] or ''
            
            if trade_time == '09:00:00':
                interest = Decimal('0')
                if '融券购回:' in remark:
                    try:
                        interest_str = remark.split('融券购回:')[1].strip()
                        interest = Decimal(interest_str)
                    except:
                        pass
                total_income += trade_amount + interest
            else:
                total_expense += trade_amount
        
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'net_profit': total_income - total_expense
        }
