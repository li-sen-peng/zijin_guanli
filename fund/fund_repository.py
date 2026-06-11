from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from .fund_models import FundAccount, FundTransaction, RiskConfig, TransactionType, AccountStatus, TransactionStatus
from utils.db import fetch_one, fetch_all, execute_query, execute_in_transaction, get_connection

class FundRepository:
    @staticmethod
    def get_account(account_id: str) -> Optional[FundAccount]:
        sql = '''SELECT account_id, user_id, available_balance, frozen_balance, 
                        total_assets, currency, status, created_at, updated_at
                 FROM fund_account WHERE account_id = ?'''
        row = fetch_one(sql, (account_id,))
        if row:
            return FundAccount(
                account_id=row[0],
                user_id=row[1],
                available_balance=Decimal(str(row[2])),
                frozen_balance=Decimal(str(row[3])),
                total_assets=Decimal(str(row[4])),
                currency=row[5],
                status=AccountStatus(row[6]),
                created_at=row[7],
                updated_at=row[8]
            )
        return None
    
    @staticmethod
    def get_account_by_user_id(user_id: str) -> Optional[FundAccount]:
        sql = '''SELECT account_id, user_id, available_balance, frozen_balance, 
                        total_assets, currency, status, created_at, updated_at
                 FROM fund_account WHERE user_id = ?'''
        row = fetch_one(sql, (user_id,))
        if row:
            return FundAccount(
                account_id=row[0],
                user_id=row[1],
                available_balance=Decimal(str(row[2])),
                frozen_balance=Decimal(str(row[3])),
                total_assets=Decimal(str(row[4])),
                currency=row[5],
                status=AccountStatus(row[6]),
                created_at=row[7],
                updated_at=row[8]
            )
        return None

    @staticmethod
    def create_account(account: FundAccount) -> bool:
        sql = '''INSERT INTO fund_account 
                 (account_id, user_id, available_balance, frozen_balance, 
                  total_assets, currency, status, created_at, updated_at)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'''
        try:
            execute_query(sql, (
                account.account_id,
                account.user_id,
                str(account.available_balance),
                str(account.frozen_balance),
                str(account.total_assets),
                account.currency,
                account.status.value,
                account.created_at,
                account.updated_at
            ))
            return True
        except Exception:
            return False

    @staticmethod
    def update_account(account: FundAccount) -> bool:
        sql = '''UPDATE fund_account 
                 SET available_balance = ?, frozen_balance = ?, total_assets = ?, 
                     status = ?, updated_at = ?
                 WHERE account_id = ?'''
        try:
            execute_query(sql, (
                str(account.available_balance),
                str(account.frozen_balance),
                str(account.total_assets),
                account.status.value,
                datetime.now(),
                account.account_id
            ))
            return True
        except Exception:
            return False

    @staticmethod
    def update_account_status(account_id: str, status: AccountStatus) -> bool:
        sql = 'UPDATE fund_account SET status = ?, updated_at = ? WHERE account_id = ?'
        try:
            execute_query(sql, (status.value, datetime.now(), account_id))
            return True
        except Exception:
            return False

    @staticmethod
    def transaction_exists(account_id: str, unique_key: str) -> bool:
        sql = '''SELECT COUNT(*) FROM fund_transaction 
                 WHERE account_id = ? AND stock_code = ? AND business_name = ? AND amount = ? AND DATE(created_at) = ?'''
        parts = unique_key.split('_')
        if len(parts) >= 4:
            try:
                date_str = parts[0]
                stock_code = parts[1]
                business_name = '_'.join(parts[2:-1])
                amount = parts[-1]
                
                date_formatted = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
                
                row = fetch_one(sql, (account_id, stock_code, business_name, amount, date_formatted))
                return row[0] > 0 if row else False
            except:
                pass
        
        return False

    @staticmethod
    def delete_duplicate_transactions(account_id: str) -> int:
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            sql = '''SELECT MIN(transaction_id), DATE(created_at), stock_code, business_name, amount 
                     FROM fund_transaction 
                     WHERE account_id = ?
                     GROUP BY DATE(created_at), stock_code, business_name, amount
                     HAVING COUNT(*) > 1'''
            cursor.execute(sql, (account_id,))
            duplicates = cursor.fetchall()
            
            if not duplicates:
                if conn:
                    conn.close()
                return 0
            
            deleted_count = 0
            for row in duplicates:
                keep_id = row[0]
                date_str = row[1]
                stock_code = row[2]
                business_name = row[3]
                amount = row[4]
                
                delete_sql = '''DELETE FROM fund_transaction 
                               WHERE account_id = ? 
                                 AND DATE(created_at) = ? 
                                 AND stock_code = ? 
                                 AND business_name = ? 
                                 AND amount = ? 
                                 AND transaction_id != ?'''
                cursor.execute(delete_sql, (account_id, date_str, stock_code, business_name, amount, keep_id))
                deleted_count += cursor.rowcount
            
            conn.commit()
            conn.close()
            return deleted_count
        except Exception as e:
            if conn:
                conn.close()
            return 0

    @staticmethod
    def create_transaction(transaction: FundTransaction) -> bool:
        sql = '''INSERT INTO fund_transaction 
                 (transaction_id, account_id, type, amount, balance_before, 
                  balance_after, related_order_id, description, status, created_at,
                  stock_code, stock_name, short_name, price, quantity, 
                  business_name, remaining_balance, shareholder_code, currency, remark)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
        try:
            execute_query(sql, (
                transaction.transaction_id,
                transaction.account_id,
                transaction.transaction_type.value,
                str(transaction.amount),
                str(transaction.balance_before),
                str(transaction.balance_after),
                transaction.related_order_id,
                transaction.description,
                transaction.status.value,
                transaction.created_at,
                transaction.stock_code,
                transaction.stock_name,
                transaction.short_name,
                transaction.price,
                transaction.quantity,
                transaction.business_name,
                transaction.remaining_balance,
                transaction.shareholder_code,
                transaction.currency,
                transaction.remark
            ))
            return True
        except Exception:
            return False

    @staticmethod
    def update_transaction_status(transaction_id: str, status: TransactionStatus) -> bool:
        sql = 'UPDATE fund_transaction SET status = ? WHERE transaction_id = ?'
        try:
            execute_query(sql, (status.value, transaction_id))
            return True
        except Exception:
            return False
    
    @staticmethod
    def delete_transaction(transaction_id: str) -> bool:
        sql = 'DELETE FROM fund_transaction WHERE transaction_id = ?'
        try:
            execute_query(sql, (transaction_id,))
            return True
        except Exception:
            return False
    
    @staticmethod
    def move_to_recycle_bin(transaction_id: str, recycle_id: str) -> bool:
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            sql_select = '''SELECT transaction_id, account_id, type, amount, balance_before, 
                                   balance_after, related_order_id, description, status, created_at,
                                   stock_code, stock_name, short_name, price, quantity,
                                   business_name, remaining_balance, shareholder_code, currency, remark
                            FROM fund_transaction WHERE transaction_id = ?'''
            cursor.execute(sql_select, (transaction_id,))
            row = cursor.fetchone()
            
            if not row:
                if conn:
                    conn.close()
                return False
            
            sql_insert = '''INSERT INTO fund_recycle_bin 
                           (recycle_id, transaction_id, account_id, type, amount, 
                            balance_before, balance_after, related_order_id, description, 
                            status, created_at, stock_code, stock_name, short_name, 
                            price, quantity, business_name, remaining_balance, 
                            shareholder_code, currency, remark)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
            cursor.execute(sql_insert, (recycle_id,) + row)
            
            sql_delete = 'DELETE FROM fund_transaction WHERE transaction_id = ?'
            cursor.execute(sql_delete, (transaction_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            if conn:
                conn.close()
            return False
    
    @staticmethod
    def get_recycle_bin_records(account_id: str = None) -> list:
        sql = '''SELECT recycle_id, transaction_id, account_id, type, amount, 
                       balance_before, balance_after, related_order_id, description, 
                       status, created_at, deleted_at, stock_code, stock_name, 
                       short_name, price, quantity, business_name, remaining_balance, 
                       shareholder_code, currency, remark
                FROM fund_recycle_bin'''
        
        params = []
        if account_id:
            sql += ' WHERE account_id = ?'
            params.append(account_id)
        
        sql += ' ORDER BY deleted_at DESC'
        rows = fetch_all(sql, tuple(params))
        return rows
    
    @staticmethod
    def restore_from_recycle_bin(recycle_id: str) -> bool:
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            sql_select = '''SELECT transaction_id, account_id, type, amount, balance_before, 
                                   balance_after, related_order_id, description, status, created_at,
                                   stock_code, stock_name, short_name, price, quantity,
                                   business_name, remaining_balance, shareholder_code, currency, remark
                            FROM fund_recycle_bin WHERE recycle_id = ?'''
            cursor.execute(sql_select, (recycle_id,))
            row = cursor.fetchone()
            
            if not row:
                if conn:
                    conn.close()
                return False
            
            sql_insert = '''INSERT INTO fund_transaction 
                           (transaction_id, account_id, type, amount, 
                            balance_before, balance_after, related_order_id, description, 
                            status, created_at, stock_code, stock_name, short_name, 
                            price, quantity, business_name, remaining_balance, 
                            shareholder_code, currency, remark)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
            cursor.execute(sql_insert, row)
            
            sql_delete = 'DELETE FROM fund_recycle_bin WHERE recycle_id = ?'
            cursor.execute(sql_delete, (recycle_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            if conn:
                conn.close()
            return False
    
    @staticmethod
    def delete_from_recycle_bin(recycle_id: str) -> bool:
        sql = 'DELETE FROM fund_recycle_bin WHERE recycle_id = ?'
        try:
            execute_query(sql, (recycle_id,))
            return True
        except Exception:
            return False
    
    @staticmethod
    def clear_recycle_bin(account_id: str = None) -> int:
        if account_id:
            sql = 'DELETE FROM fund_recycle_bin WHERE account_id = ?'
            params = (account_id,)
        else:
            sql = 'DELETE FROM fund_recycle_bin'
            params = None
        
        try:
            cursor = execute_query(sql, params)
            return cursor.rowcount if cursor else 0
        except Exception:
            return 0

    @staticmethod
    def get_transaction(transaction_id: str) -> Optional[FundTransaction]:
        sql = '''SELECT transaction_id, account_id, type, amount, balance_before, 
                        balance_after, related_order_id, description, status, created_at,
                        stock_code, stock_name, short_name, price, quantity,
                        business_name, remaining_balance, shareholder_code, currency, remark
                 FROM fund_transaction WHERE transaction_id = ?'''
        row = fetch_one(sql, (transaction_id,))
        if row:
            return FundTransaction(
                transaction_id=row[0],
                account_id=row[1],
                transaction_type=TransactionType(row[2]),
                amount=Decimal(str(row[3])),
                balance_before=Decimal(str(row[4])),
                balance_after=Decimal(str(row[5])),
                related_order_id=row[6],
                description=row[7],
                status=TransactionStatus(row[8]),
                created_at=row[9],
                stock_code=row[10],
                stock_name=row[11],
                short_name=row[12],
                price=row[13],
                quantity=row[14],
                business_name=row[15],
                remaining_balance=row[16],
                shareholder_code=row[17],
                currency=row[18],
                remark=row[19]
            )
        return None

    @staticmethod
    def get_transactions(account_id: str, start_time: Optional[datetime] = None,
                        end_time: Optional[datetime] = None, transaction_type: Optional[str] = None) -> List[FundTransaction]:
        sql = '''SELECT transaction_id, account_id, type, amount, balance_before, 
                        balance_after, related_order_id, description, status, created_at,
                        stock_code, stock_name, short_name, price, quantity,
                        business_name, remaining_balance, shareholder_code, currency, remark
                 FROM fund_transaction WHERE account_id = ?'''
        params = [account_id]
        
        if start_time:
            sql += ' AND created_at >= ?'
            params.append(start_time)
        if end_time:
            sql += ' AND created_at <= ?'
            params.append(end_time)
        if transaction_type:
            sql += ' AND type = ?'
            params.append(transaction_type)
        
        sql += ' ORDER BY created_at DESC'
        rows = fetch_all(sql, tuple(params))
        
        transactions = []
        for row in rows:
            transactions.append(FundTransaction(
                transaction_id=row[0],
                account_id=row[1],
                transaction_type=TransactionType(row[2]),
                amount=Decimal(str(row[3])),
                balance_before=Decimal(str(row[4])),
                balance_after=Decimal(str(row[5])),
                related_order_id=row[6],
                description=row[7],
                status=TransactionStatus(row[8]),
                created_at=row[9],
                stock_code=row[10],
                stock_name=row[11],
                short_name=row[12],
                price=row[13],
                quantity=row[14],
                business_name=row[15],
                remaining_balance=row[16],
                shareholder_code=row[17],
                currency=row[18],
                remark=row[19]
            ))
        return transactions

    @staticmethod
    def get_daily_withdraw_total(account_id: str, date: datetime) -> Decimal:
        start_of_day = datetime(date.year, date.month, date.day)
        end_of_day = datetime(date.year, date.month, date.day, 23, 59, 59)
        
        sql = '''SELECT COALESCE(SUM(amount), 0) FROM fund_transaction 
                 WHERE account_id = ? AND type = 'WITHDRAW' 
                 AND status = 'SUCCESS' 
                 AND created_at >= ? AND created_at <= ?'''
        row = fetch_one(sql, (account_id, start_of_day, end_of_day))
        return Decimal(str(row[0])) if row else Decimal('0')

    @staticmethod
    def get_holdings(account_id: str) -> List[dict]:
        sql = '''SELECT holding_id, account_id, stock_code, stock_name, short_name,
                        quantity, sellable_quantity, today_buy_quantity, today_sell_quantity,
                        cost_price, current_price, market_value, 
                        profit_loss, profit_ratio, position_ratio, shareholder_code,
                        created_at, updated_at
                 FROM fund_holding WHERE account_id = ? ORDER BY market_value DESC'''
        rows = fetch_all(sql, (account_id,))
        holdings = []
        for row in rows:
            holdings.append({
                'holding_id': row[0],
                'account_id': row[1],
                'stock_code': row[2],
                'stock_name': row[3],
                'short_name': row[4],
                'quantity': Decimal(str(row[5])),
                'sellable_quantity': Decimal(str(row[6])),
                'today_buy_quantity': Decimal(str(row[7])),
                'today_sell_quantity': Decimal(str(row[8])),
                'cost_price': Decimal(str(row[9])),
                'current_price': Decimal(str(row[10])),
                'market_value': Decimal(str(row[11])),
                'profit_loss': Decimal(str(row[12])),
                'profit_ratio': Decimal(str(row[13])),
                'position_ratio': Decimal(str(row[14])),
                'shareholder_code': row[15],
                'created_at': row[16],
                'updated_at': row[17]
            })
        return holdings

    @staticmethod
    def upsert_holding(account_id: str, stock_code: str, stock_name: str, short_name: str,
                       quantity: Decimal, sellable_quantity: Decimal,
                       today_buy_quantity: Decimal, today_sell_quantity: Decimal,
                       cost_price: Decimal, current_price: Decimal,
                       market_value: Decimal, profit_loss: Decimal,
                       profit_ratio: Decimal, position_ratio: Decimal,
                       shareholder_code: str = None) -> bool:
        sql = '''SELECT holding_id FROM fund_holding WHERE account_id = ? AND stock_code = ?'''
        row = fetch_one(sql, (account_id, stock_code))
        now = datetime.now()
        
        if row:
            sql = '''UPDATE fund_holding SET stock_name = ?, short_name = ?, quantity = ?, 
                     sellable_quantity = ?, today_buy_quantity = ?, today_sell_quantity = ?,
                     cost_price = ?, current_price = ?, 
                     market_value = ?, profit_loss = ?, profit_ratio = ?, 
                     position_ratio = ?, shareholder_code = ?, updated_at = ?
                     WHERE account_id = ? AND stock_code = ?'''
            try:
                execute_query(sql, (
                    stock_name, short_name, str(quantity), str(sellable_quantity),
                    str(today_buy_quantity), str(today_sell_quantity),
                    str(cost_price), str(current_price), str(market_value),
                    str(profit_loss), str(profit_ratio), str(position_ratio),
                    shareholder_code, now, account_id, stock_code
                ))
                return True
            except Exception:
                return False
        else:
            sql = '''INSERT INTO fund_holding 
                     (holding_id, account_id, stock_code, stock_name, short_name,
                      quantity, sellable_quantity, today_buy_quantity, today_sell_quantity,
                      cost_price, current_price, market_value,
                      profit_loss, profit_ratio, position_ratio, shareholder_code,
                      created_at, updated_at)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
            try:
                execute_query(sql, (
                    f"hold_{account_id}_{stock_code}_{int(now.timestamp())}",
                    account_id, stock_code, stock_name, short_name,
                    str(quantity), str(sellable_quantity),
                    str(today_buy_quantity), str(today_sell_quantity),
                    str(cost_price), str(current_price), str(market_value),
                    str(profit_loss), str(profit_ratio), str(position_ratio),
                    shareholder_code, now, now
                ))
                return True
            except Exception:
                return False

    @staticmethod
    def clear_holdings(account_id: str) -> bool:
        sql = 'DELETE FROM fund_holding WHERE account_id = ?'
        try:
            execute_query(sql, (account_id,))
            return True
        except Exception:
            return False

    @staticmethod
    def get_risk_config(user_id: str) -> Optional[RiskConfig]:
        sql = '''SELECT user_id, daily_withdraw_limit, single_withdraw_limit, 
                        max_position_ratio, max_risk_ratio, enabled
                 FROM risk_config WHERE user_id = ?'''
        row = fetch_one(sql, (user_id,))
        if row:
            return RiskConfig(
                user_id=row[0],
                daily_withdraw_limit=Decimal(str(row[1])),
                single_withdraw_limit=Decimal(str(row[2])),
                max_position_ratio=Decimal(str(row[3])),
                max_risk_ratio=Decimal(str(row[4])),
                enabled=bool(row[5])
            )
        return None

    @staticmethod
    def create_or_update_risk_config(config: RiskConfig) -> bool:
        existing = FundRepository.get_risk_config(config.user_id)
        if existing:
            sql = '''UPDATE risk_config 
                     SET daily_withdraw_limit = ?, single_withdraw_limit = ?, 
                         max_position_ratio = ?, max_risk_ratio = ?, enabled = ?
                     WHERE user_id = ?'''
            try:
                execute_query(sql, (
                    str(config.daily_withdraw_limit),
                    str(config.single_withdraw_limit),
                    str(config.max_position_ratio),
                    str(config.max_risk_ratio),
                    config.enabled,
                    config.user_id
                ))
                return True
            except Exception:
                return False
        else:
            sql = '''INSERT INTO risk_config 
                     (user_id, daily_withdraw_limit, single_withdraw_limit, 
                      max_position_ratio, max_risk_ratio, enabled)
                     VALUES (?, ?, ?, ?, ?, ?)'''
            try:
                execute_query(sql, (
                    config.user_id,
                    str(config.daily_withdraw_limit),
                    str(config.single_withdraw_limit),
                    str(config.max_position_ratio),
                    str(config.max_risk_ratio),
                    config.enabled
                ))
                return True
            except Exception:
                return False

    @staticmethod
    def execute_transaction(sql_statements):
        return execute_in_transaction(sql_statements)