import uuid
from decimal import Decimal
from datetime import datetime
from typing import Optional, List
from .fund_models import FundAccount, FundTransaction, TransactionType, AccountStatus, TransactionStatus
from .fund_repository import FundRepository
from .risk_control import RiskControl
from .fund_dto import TransactionResult
from utils.db import init_db
from utils.logger import logger

class FundManager:
    def __init__(self):
        logger.info("资金管理模块初始化")
        init_db()
        logger.info("数据库初始化完成")

    def get_account(self, account_id: str) -> Optional[FundAccount]:
        logger.debug(f"查询账户: account_id={account_id}")
        account = FundRepository.get_account(account_id)
        if account:
            logger.debug(f"账户查询成功: account_id={account_id}, available_balance={account.available_balance}")
        else:
            logger.warning(f"账户不存在: account_id={account_id}")
        return account
    
    def get_account_by_user_id(self, user_id: str) -> Optional[FundAccount]:
        logger.debug(f"按用户ID查询账户: user_id={user_id}")
        account = FundRepository.get_account_by_user_id(user_id)
        if account:
            logger.debug(f"账户查询成功: user_id={user_id}, account_id={account.account_id}")
        else:
            logger.debug(f"未找到账户: user_id={user_id}")
        return account

    def create_account(self, user_id: str) -> FundAccount:
        logger.info(f"创建账户: user_id={user_id}")
        account_id = str(uuid.uuid4())
        account = FundAccount(
            account_id=account_id,
            user_id=user_id,
            available_balance=Decimal('0.0000'),
            frozen_balance=Decimal('0.0000'),
            total_assets=Decimal('0.0000'),
            currency='CNY',
            status=AccountStatus.ACTIVE,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        success = FundRepository.create_account(account)
        if success:
            logger.info(f"账户创建成功: account_id={account_id}, user_id={user_id}")
        else:
            logger.error(f"账户创建失败: user_id={user_id}")
        return account

    def update_account_status(self, account_id: str, status: AccountStatus) -> bool:
        logger.info(f"更新账户状态: account_id={account_id}, status={status.value}")
        success = FundRepository.update_account_status(account_id, status)
        if success:
            logger.info(f"账户状态更新成功: account_id={account_id}, status={status.value}")
        else:
            logger.error(f"账户状态更新失败: account_id={account_id}, status={status.value}")
        return success

    def deposit(self, account_id: str, amount: Decimal, transaction_time: datetime = None) -> TransactionResult:
        logger.info(f"入金请求: account_id={account_id}, amount={amount}, time={transaction_time}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"入金失败: 账户不存在, account_id={account_id}")
            return TransactionResult(success=False, message="账户不存在")
        
        logger.debug(f"获取账户信息: available_balance={account.available_balance}, status={account.status.value}")
        
        valid, message = RiskControl.validate_deposit(account, amount)
        if not valid:
            logger.warning(f"入金校验失败: account_id={account_id}, amount={amount}, reason={message}")
            return TransactionResult(success=False, message=message)
        
        balance_before = account.available_balance
        account.available_balance += amount
        account.total_assets += amount
        balance_after = account.available_balance
        
        logger.debug(f"余额变更: balance_before={balance_before}, balance_after={balance_after}")
        
        transaction_id = str(uuid.uuid4())
        t_time = transaction_time or datetime.now()
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            description=f"入金 {amount}",
            status=TransactionStatus.SUCCESS,
            created_at=t_time
        )
        
        FundRepository.update_account(account)
        FundRepository.create_transaction(transaction)
        
        logger.info(f"入金成功: account_id={account_id}, amount={amount}, transaction_id={transaction_id}")
        
        return TransactionResult(
            success=True,
            message="入金成功",
            transaction_id=transaction_id,
            balance_after=balance_after
        )

    def withdraw(self, account_id: str, amount: Decimal, transaction_time: datetime = None) -> TransactionResult:
        logger.info(f"出金请求: account_id={account_id}, amount={amount}, time={transaction_time}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"出金失败: 账户不存在, account_id={account_id}")
            return TransactionResult(success=False, message="账户不存在")
        
        logger.debug(f"获取账户信息: available_balance={account.available_balance}, status={account.status.value}")
        
        valid, message = RiskControl.validate_withdraw(account, amount)
        if not valid:
            logger.warning(f"出金校验失败: account_id={account_id}, amount={amount}, reason={message}")
            return TransactionResult(success=False, message=message)
        
        balance_before = account.available_balance
        account.available_balance -= amount
        account.total_assets -= amount
        balance_after = account.available_balance
        
        logger.debug(f"余额变更: balance_before={balance_before}, balance_after={balance_after}")
        
        transaction_id = str(uuid.uuid4())
        t_time = transaction_time or datetime.now()
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType.WITHDRAW,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            description=f"出金 {amount}",
            status=TransactionStatus.SUCCESS,
            created_at=t_time
        )
        
        FundRepository.update_account(account)
        FundRepository.create_transaction(transaction)
        
        logger.info(f"出金成功: account_id={account_id}, amount={amount}, transaction_id={transaction_id}")
        
        return TransactionResult(
            success=True,
            message="出金成功",
            transaction_id=transaction_id,
            balance_after=balance_after
        )

    def freeze_funds(self, account_id: str, amount: Decimal, order_id: str) -> TransactionResult:
        logger.info(f"冻结资金请求: account_id={account_id}, amount={amount}, order_id={order_id}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"冻结失败: 账户不存在, account_id={account_id}")
            return TransactionResult(success=False, message="账户不存在")
        
        logger.debug(f"获取账户信息: available_balance={account.available_balance}, frozen_balance={account.frozen_balance}")
        
        valid, message = RiskControl.validate_freeze(account, amount)
        if not valid:
            logger.warning(f"冻结校验失败: account_id={account_id}, amount={amount}, order_id={order_id}, reason={message}")
            return TransactionResult(success=False, message=message)
        
        balance_before = account.available_balance
        account.available_balance -= amount
        account.frozen_balance += amount
        balance_after = account.available_balance
        
        logger.debug(f"余额变更: available_before={balance_before}, available_after={balance_after}, frozen={account.frozen_balance}")
        
        transaction_id = str(uuid.uuid4())
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType.FREEZE,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            related_order_id=order_id,
            description=f"冻结资金 {amount} (订单: {order_id})",
            status=TransactionStatus.SUCCESS,
            created_at=datetime.now()
        )
        
        FundRepository.update_account(account)
        FundRepository.create_transaction(transaction)
        
        logger.info(f"冻结成功: account_id={account_id}, amount={amount}, order_id={order_id}, transaction_id={transaction_id}")
        
        return TransactionResult(
            success=True,
            message="资金冻结成功",
            transaction_id=transaction_id,
            balance_after=balance_after
        )

    def unfreeze_funds(self, account_id: str, amount: Decimal, order_id: str) -> TransactionResult:
        logger.info(f"解冻资金请求: account_id={account_id}, amount={amount}, order_id={order_id}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"解冻失败: 账户不存在, account_id={account_id}")
            return TransactionResult(success=False, message="账户不存在")
        
        logger.debug(f"获取账户信息: available_balance={account.available_balance}, frozen_balance={account.frozen_balance}")
        
        valid, message = RiskControl.validate_unfreeze(account, amount)
        if not valid:
            logger.warning(f"解冻校验失败: account_id={account_id}, amount={amount}, order_id={order_id}, reason={message}")
            return TransactionResult(success=False, message=message)
        
        balance_before = account.available_balance
        account.frozen_balance -= amount
        account.available_balance += amount
        balance_after = account.available_balance
        
        logger.debug(f"余额变更: available_before={balance_before}, available_after={balance_after}, frozen={account.frozen_balance}")
        
        transaction_id = str(uuid.uuid4())
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType.UNFREEZE,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            related_order_id=order_id,
            description=f"解冻资金 {amount} (订单: {order_id})",
            status=TransactionStatus.SUCCESS,
            created_at=datetime.now()
        )
        
        FundRepository.update_account(account)
        FundRepository.create_transaction(transaction)
        
        logger.info(f"解冻成功: account_id={account_id}, amount={amount}, order_id={order_id}, transaction_id={transaction_id}")
        
        return TransactionResult(
            success=True,
            message="资金解冻成功",
            transaction_id=transaction_id,
            balance_after=balance_after
        )

    def settle_trade(self, account_id: str, amount: Decimal, order_id: str) -> TransactionResult:
        logger.info(f"交易结算请求: account_id={account_id}, amount={amount}, order_id={order_id}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"结算失败: 账户不存在, account_id={account_id}")
            return TransactionResult(success=False, message="账户不存在")
        
        logger.debug(f"获取账户信息: frozen_balance={account.frozen_balance}, total_assets={account.total_assets}")
        
        if account.frozen_balance < amount:
            logger.warning(f"结算失败: 冻结余额不足, account_id={account_id}, frozen_balance={account.frozen_balance}, amount={amount}")
            return TransactionResult(success=False, message="冻结余额不足")
        
        balance_before = account.available_balance
        account.frozen_balance -= amount
        account.total_assets -= amount
        balance_after = account.available_balance
        
        logger.debug(f"余额变更: frozen_before={balance_before + amount}, frozen_after={account.frozen_balance}, total_assets={account.total_assets}")
        
        transaction_id = str(uuid.uuid4())
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType.TRADE,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            related_order_id=order_id,
            description=f"交易结算 {amount} (订单: {order_id})",
            status=TransactionStatus.SUCCESS,
            created_at=datetime.now()
        )
        
        FundRepository.update_account(account)
        FundRepository.create_transaction(transaction)
        
        logger.info(f"结算成功: account_id={account_id}, amount={amount}, order_id={order_id}, transaction_id={transaction_id}")
        
        return TransactionResult(
            success=True,
            message="交易结算成功",
            transaction_id=transaction_id,
            balance_after=balance_after
        )

    def get_transactions(self, account_id: str, start_time: Optional[datetime] = None,
                        end_time: Optional[datetime] = None, transaction_type: Optional[str] = None) -> List[FundTransaction]:
        logger.debug(f"查询交易记录: account_id={account_id}, start_time={start_time}, end_time={end_time}, type={transaction_type}")
        transactions = FundRepository.get_transactions(account_id, start_time, end_time, transaction_type)
        logger.debug(f"查询到交易记录: count={len(transactions)}")
        return transactions

    def get_transaction(self, transaction_id: str) -> Optional[FundTransaction]:
        logger.debug(f"查询单笔交易: transaction_id={transaction_id}")
        transaction = FundRepository.get_transaction(transaction_id)
        if transaction:
            logger.debug(f"交易查询成功: transaction_id={transaction_id}, type={transaction.transaction_type.value}")
            return transaction
        logger.warning(f"交易不存在: transaction_id={transaction_id}")
        return None
    
    def delete_transaction(self, transaction_id: str) -> bool:
        logger.info(f"删除交易记录: transaction_id={transaction_id}")
        transaction = FundRepository.get_transaction(transaction_id)
        if not transaction:
            logger.warning(f"删除失败: 交易记录不存在, transaction_id={transaction_id}")
            return False
        
        recycle_id = f"recycle_{str(uuid.uuid4())}"
        success = FundRepository.move_to_recycle_bin(transaction_id, recycle_id)
        if success:
            logger.info(f"交易记录已移至回收站: transaction_id={transaction_id}, recycle_id={recycle_id}")
        else:
            logger.error(f"移至回收站失败: transaction_id={transaction_id}")
        return success
    
    def get_recycle_bin_records(self, account_id: str = None) -> list:
        logger.debug(f"查询回收站记录: account_id={account_id}")
        records = FundRepository.get_recycle_bin_records(account_id)
        logger.debug(f"查询到回收站记录: count={len(records)}")
        return records
    
    def restore_from_recycle_bin(self, recycle_id: str) -> bool:
        logger.info(f"从回收站恢复记录: recycle_id={recycle_id}")
        success = FundRepository.restore_from_recycle_bin(recycle_id)
        if success:
            logger.info(f"恢复成功: recycle_id={recycle_id}")
        else:
            logger.warning(f"恢复失败: recycle_id={recycle_id}")
        return success
    
    def delete_from_recycle_bin(self, recycle_id: str) -> bool:
        logger.info(f"从回收站永久删除: recycle_id={recycle_id}")
        success = FundRepository.delete_from_recycle_bin(recycle_id)
        if success:
            logger.info(f"永久删除成功: recycle_id={recycle_id}")
        else:
            logger.error(f"永久删除失败: recycle_id={recycle_id}")
        return success
    
    def clear_recycle_bin(self, account_id: str = None) -> int:
        logger.info(f"清空回收站: account_id={account_id}")
        deleted_count = FundRepository.clear_recycle_bin(account_id)
        logger.info(f"清空完成: 删除 {deleted_count} 条记录")
        return deleted_count

    def get_holdings(self, account_id: str) -> List[dict]:
        logger.debug(f"查询持仓: account_id={account_id}")
        holdings = FundRepository.get_holdings(account_id)
        logger.debug(f"查询到持仓: count={len(holdings)}")
        return holdings
    
    def transaction_exists(self, account_id: str, unique_key: str) -> bool:
        return FundRepository.transaction_exists(account_id, unique_key)
    
    def clean_duplicate_transactions(self, account_id: str) -> int:
        logger.info(f"开始清洗重复交易记录: account_id={account_id}")
        deleted_count = FundRepository.delete_duplicate_transactions(account_id)
        logger.info(f"清洗完成: 删除重复交易 {deleted_count} 条")
        return deleted_count
    
    def record_transaction(self, account_id: str, amount: Decimal, transaction_type: str, 
                          description: str = "", transaction_time: datetime = None,
                          stock_code: str = None, stock_name: str = None,
                          short_name: str = None, price: str = None,
                          quantity: str = None, business_name: str = None,
                          remaining_balance: str = None, shareholder_code: str = None,
                          currency: str = None, remark: str = None,
                          unique_key: str = None) -> bool:
        logger.info(f"记录交易: account_id={account_id}, amount={amount}, type={transaction_type}, time={transaction_time}")
        
        account = FundRepository.get_account(account_id)
        if not account:
            logger.error(f"记录失败: 账户不存在, account_id={account_id}")
            return False
        
        t_time = transaction_time or datetime.now()
        transaction_id = str(uuid.uuid4())
        
        transaction = FundTransaction(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type=TransactionType(transaction_type) if transaction_type in ['DEPOSIT', 'WITHDRAW', 'FREEZE', 'UNFREEZE', 'TRADE'] else TransactionType.DEPOSIT,
            amount=amount,
            balance_before=account.available_balance,
            balance_after=account.available_balance,
            description=description or f"{transaction_type} {amount}",
            status=TransactionStatus.SUCCESS,
            created_at=t_time,
            stock_code=stock_code,
            stock_name=stock_name,
            short_name=short_name,
            price=price,
            quantity=quantity,
            business_name=business_name,
            remaining_balance=remaining_balance,
            shareholder_code=shareholder_code,
            currency=currency,
            remark=remark
        )
        
        FundRepository.create_transaction(transaction)
        logger.info(f"交易记录成功: account_id={account_id}, transaction_id={transaction_id}")
        return True

    def save_holding(self, account_id: str, stock_code: str, stock_name: str,
                     short_name: str, quantity: Decimal, sellable_quantity: Decimal,
                     today_buy_quantity: Decimal, today_sell_quantity: Decimal,
                     cost_price: Decimal, current_price: Decimal,
                     market_value: Decimal, profit_loss: Decimal,
                     profit_ratio: Decimal, position_ratio: Decimal,
                     shareholder_code: str = None) -> bool:
        logger.info(f"保存持仓: account_id={account_id}, stock_code={stock_code}, stock_name={stock_name}")
        success = FundRepository.upsert_holding(
            account_id, stock_code, stock_name, short_name, quantity, sellable_quantity,
            today_buy_quantity, today_sell_quantity, cost_price, current_price,
            market_value, profit_loss, profit_ratio, position_ratio, shareholder_code
        )
        if success:
            logger.info(f"持仓保存成功: {stock_code} {stock_name}, 市值={market_value}")
        else:
            logger.warning(f"持仓保存失败: {stock_code} {stock_name}")
        return success

    def clear_holdings(self, account_id: str) -> bool:
        logger.info(f"清空持仓: account_id={account_id}")
        success = FundRepository.clear_holdings(account_id)
        if success:
            logger.info(f"持仓清空成功: account_id={account_id}")
        else:
            logger.warning(f"持仓清空失败: account_id={account_id}")
        return success