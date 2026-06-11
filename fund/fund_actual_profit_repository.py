import uuid
from decimal import Decimal
from collections import deque
from datetime import datetime
from utils.db import execute_query, fetch_one, fetch_all


class FundActualProfitRepository:
    """实际盈亏数据访问层
    
    period_type: 'month', 'quarter', 'halfyear', 'year'
    period_key: 
        month -> '1'~'12'
        quarter -> 'q1'~'q4'
        halfyear -> 'first', 'second'
        year -> 'full'
    source: 'manual' | 'calculated'
    """

    @staticmethod
    def save_profit(user_id, year, period_type, period_key, profit_amount, source='manual', remark=''):
        """保存或更新实际盈亏记录"""
        # SQLite不支持Decimal，转为float
        profit_amount = float(profit_amount)
        existing = FundActualProfitRepository.get_profit(user_id, year, period_type, period_key)
        if existing:
            sql = '''
                UPDATE fund_actual_profit 
                SET profit_amount = ?, source = ?, remark = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ? AND year = ? AND period_type = ? AND period_key = ?
            '''
            execute_query(sql, (profit_amount, source, remark, user_id, year, period_type, period_key))
        else:
            profit_id = str(uuid.uuid4())
            sql = '''
                INSERT INTO fund_actual_profit 
                (profit_id, user_id, year, period_type, period_key, profit_amount, source, remark)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            '''
            execute_query(sql, (profit_id, user_id, year, period_type, period_key, profit_amount, source, remark))

    @staticmethod
    def get_profit(user_id, year, period_type, period_key):
        """获取指定期间的盈亏"""
        sql = '''
            SELECT profit_amount, source, remark FROM fund_actual_profit
            WHERE user_id = ? AND year = ? AND period_type = ? AND period_key = ?
        '''
        row = fetch_one(sql, (user_id, year, period_type, period_key))
        if row:
            return {
                'profit_amount': Decimal(str(row[0])),
                'source': row[1],
                'remark': row[2]
            }
        return None

    @staticmethod
    def get_all_profits(user_id, year):
        """获取某年所有盈亏记录"""
        sql = '''
            SELECT period_type, period_key, profit_amount, source, remark 
            FROM fund_actual_profit
            WHERE user_id = ? AND year = ?
            ORDER BY period_type, period_key
        '''
        rows = fetch_all(sql, (user_id, year))
        result = {}
        for row in rows:
            key = f"{row[0]}_{row[1]}"
            result[key] = {
                'period_type': row[0],
                'period_key': row[1],
                'profit_amount': Decimal(str(row[2])),
                'source': row[3],
                'remark': row[4]
            }
        return result

    @staticmethod
    def get_month_profits(user_id, year):
        """获取某年所有月度盈亏，返回dict {month_num: profit_amount}"""
        sql = '''
            SELECT period_key, profit_amount FROM fund_actual_profit
            WHERE user_id = ? AND year = ? AND period_type = 'month'
        '''
        rows = fetch_all(sql, (user_id, year))
        result = {}
        for row in rows:
            try:
                month_num = int(row[0])
                result[month_num] = Decimal(str(row[1]))
            except:
                pass
        return result

    @staticmethod
    def delete_profit(user_id, year, period_type, period_key):
        """删除指定期间的盈亏记录"""
        sql = '''
            DELETE FROM fund_actual_profit
            WHERE user_id = ? AND year = ? AND period_type = ? AND period_key = ?
        '''
        execute_query(sql, (user_id, year, period_type, period_key))

    @staticmethod
    def calculate_monthly_profit(user_id, year, stock_prices=None):
        """从资金流水表计算月度实际盈亏
        
        计算规则：
        1. 国债：业务名称="通用回购逆回购购回"，从备注提取利息（融券购回:xxx）
           忽略"通用回购逆回购"
        2. 理财：业务名称="证券理财红利发放"，成交数量即为盈亏
           忽略"证券理财赎回确认"和"证券理财申购确认"
        3. 股票：仅限"证券买入"和"证券卖出"，采用FIFO法计算已实现盈亏
        
        Returns:
            dict: {month_num: profit_amount} 月度盈亏
            dict: {stock_code: {'name': str, 'quantity': int, 'cost': float}} 未卖出股票信息
        """
        # 从资金流水表读取数据
        sql = '''
            SELECT created_at, business_name, stock_code, stock_name, quantity, amount, remark
            FROM fund_transaction
            WHERE account_id IN (SELECT account_id FROM fund_account WHERE user_id = ?)
            ORDER BY created_at ASC
        '''
        all_records = fetch_all(sql, (user_id,))
        
        monthly_profit = {}  # {month_num: Decimal}
        # 股票FIFO队列：{stock_code: deque([[剩余数量, 买入成本总额], ...])}
        stock_queues = {}
        # 未卖出股票信息
        unsold_stocks = {}
        
        for record in all_records:
            created_at = record[0] if len(record) > 0 else ''
            business_name = record[1] if len(record) > 1 else ''
            stock_code = record[2] if len(record) > 2 else ''
            stock_name = record[3] if len(record) > 3 else ''
            quantity_str = record[4] if len(record) > 4 else '0'
            amount = record[5] if len(record) > 5 else 0
            remark = record[6] if len(record) > 6 else ''
            
            # 解析日期，获取月份
            if not created_at:
                continue
            try:
                if isinstance(created_at, str):
                    dt = datetime.strptime(created_at[:10], '%Y-%m-%d')
                else:
                    dt = created_at
                record_year = dt.year
                month_num = dt.month
            except:
                continue
            
            # 只处理指定年份
            if record_year != year:
                continue
            
            if month_num not in monthly_profit:
                monthly_profit[month_num] = Decimal('0')
            
            # === 1. 国债统计 ===
            if business_name == '通用回购逆回购购回':
                # 从备注提取利息：融券购回:173.91实际占款天数：6-888880
                if '融券购回:' in remark:
                    try:
                        interest_str = remark.split('融券购回:')[1].split('实际占款')[0].strip()
                        interest = Decimal(interest_str)
                        monthly_profit[month_num] += interest
                    except:
                        pass
                continue
            
            if business_name == '通用回购逆回购':
                # 忽略
                continue
            
            # === 2. 理财统计 ===
            if business_name == '证券理财红利发放':
                # 成交数量即为盈亏
                try:
                    profit = Decimal(str(quantity_str))
                    monthly_profit[month_num] += profit
                except:
                    pass
                continue
            
            if business_name in ('证券理财申购确认', '证券理财赎回确认'):
                # 忽略
                continue
            
            # === 3. 股票统计（FIFO法）===
            if business_name in ('证券买入', '证券卖出'):
                if not stock_code:
                    continue
                
                try:
                    qty = Decimal(str(quantity_str))
                    amt = Decimal(str(amount))
                except:
                    continue
                
                if stock_code not in stock_queues:
                    stock_queues[stock_code] = deque()
                    unsold_stocks[stock_code] = {'name': stock_name, 'quantity': 0, 'cost': 0.0}
                
                if business_name == '证券买入':
                    # 买入：数量正，金额正（成本）
                    if qty > 0:
                        stock_queues[stock_code].append([qty, amt])  # [数量, 成本]
                        unsold_stocks[stock_code]['quantity'] += int(qty)
                        unsold_stocks[stock_code]['cost'] += float(amt)
                
                elif business_name == '证券卖出':
                    # 卖出：数量负，金额正（收入）
                    sell_qty = abs(qty)
                    sell_amount = amt  # 卖出收入
                    remaining = sell_qty
                    matched_cost = Decimal('0')
                    
                    while remaining > 0 and stock_queues[stock_code]:
                        buy_qty, buy_cost = stock_queues[stock_code][0]
                        if buy_qty <= remaining:
                            # 完全消耗这一笔买入
                            matched_cost += buy_cost
                            remaining -= buy_qty
                            stock_queues[stock_code].popleft()
                        else:
                            # 部分消耗
                            portion = remaining / buy_qty
                            matched_cost += buy_cost * portion
                            stock_queues[stock_code][0][0] -= remaining
                            stock_queues[stock_code][0][1] -= buy_cost * portion
                            remaining = Decimal('0')
                    
                    if remaining > 0:
                        # 卖出数量无法完全匹配历史买入
                        matched_sell_qty = sell_qty - remaining
                        if matched_sell_qty > 0:
                            sell_amount_matched = sell_amount * (matched_sell_qty / sell_qty)
                            profit = sell_amount_matched - matched_cost
                            monthly_profit[month_num] += profit
                    else:
                        # 完全匹配：盈亏 = 卖出收入 - 匹配成本
                        profit = sell_amount - matched_cost
                        monthly_profit[month_num] += profit
                    
                    # 更新未卖出信息
                    unsold_stocks[stock_code]['quantity'] -= int(sell_qty)
                    unsold_stocks[stock_code]['cost'] -= float(matched_cost)
                
                continue
        
        # 清理未卖出股票（只保留有持仓的）
        final_unsold = {}
        for code, info in unsold_stocks.items():
            if info['quantity'] > 0:
                final_unsold[code] = info
                # 如果提供了最新价格，计算浮动盈亏
                if stock_prices and code in stock_prices:
                    latest_price = Decimal(str(stock_prices[code]))
                    market_value = latest_price * Decimal(str(info['quantity']))
                    floating_profit = market_value - Decimal(str(info['cost']))
                    current_month = datetime.now().month
                    if current_month not in monthly_profit:
                        monthly_profit[current_month] = Decimal('0')
                    monthly_profit[current_month] += floating_profit
        
        return monthly_profit, final_unsold

    @staticmethod
    def calculate_and_save_monthly(user_id, year, stock_prices=None):
        """从资金流水计算月度盈亏并保存（国债利息+理财红利+股票FIFO）"""
        monthly_profit, unsold_stocks = FundActualProfitRepository.calculate_monthly_profit(user_id, year, stock_prices)
        
        for month_num, profit in monthly_profit.items():
            FundActualProfitRepository.save_profit(
                user_id, year, 'month', str(month_num), profit,
                source='calculated', remark='从资金流水自动计算(国债+理财+股票FIFO)'
            )
        
        return unsold_stocks

    @staticmethod
    def calculate_and_save_quarterly(user_id, year):
        """从月度数据计算季度盈亏并保存"""
        month_profits = FundActualProfitRepository.get_month_profits(user_id, year)
        quarter_months = {'q1': [1, 2, 3], 'q2': [4, 5, 6], 'q3': [7, 8, 9], 'q4': [10, 11, 12]}
        for q, months in quarter_months.items():
            total = sum(month_profits.get(m, Decimal('0')) for m in months)
            FundActualProfitRepository.save_profit(
                user_id, year, 'quarter', q, total,
                source='calculated', remark='从月度数据汇总'
            )

    @staticmethod
    def calculate_and_save_halfyear(user_id, year):
        """从月度数据计算半年盈亏并保存"""
        month_profits = FundActualProfitRepository.get_month_profits(user_id, year)
        first_half = sum(month_profits.get(m, Decimal('0')) for m in range(1, 7))
        second_half = sum(month_profits.get(m, Decimal('0')) for m in range(7, 13))
        FundActualProfitRepository.save_profit(
            user_id, year, 'halfyear', 'first', first_half,
            source='calculated', remark='从月度数据汇总'
        )
        FundActualProfitRepository.save_profit(
            user_id, year, 'halfyear', 'second', second_half,
            source='calculated', remark='从月度数据汇总'
        )

    @staticmethod
    def calculate_and_save_yearly(user_id, year):
        """从月度数据计算年度盈亏并保存"""
        month_profits = FundActualProfitRepository.get_month_profits(user_id, year)
        total = sum(month_profits.values())
        FundActualProfitRepository.save_profit(
            user_id, year, 'year', 'full', total,
            source='calculated', remark='从月度数据汇总'
        )

    @staticmethod
    def calculate_all(user_id, year, stock_prices=None):
        """一键计算所有期间的盈亏"""
        FundActualProfitRepository.calculate_and_save_monthly(user_id, year, stock_prices)
        FundActualProfitRepository.calculate_and_save_quarterly(user_id, year)
        FundActualProfitRepository.calculate_and_save_halfyear(user_id, year)
        FundActualProfitRepository.calculate_and_save_yearly(user_id, year)
