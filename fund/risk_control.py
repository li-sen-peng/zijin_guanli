from decimal import Decimal
from datetime import datetime
from typing import Optional, Tuple
from .fund_models import FundAccount, RiskConfig, AccountStatus
from .fund_repository import FundRepository
from utils.logger import logger

class RiskControl:
    @staticmethod
    def check_account_status(account: FundAccount) -> Tuple[bool, str]:
        logger.debug(f"校验账户状态: account_id={account.account_id}, status={account.status.value}")
        if account.status != AccountStatus.ACTIVE:
            logger.warning(f"账户状态异常: account_id={account.account_id}, status={account.status.value}")
            return False, f"账户状态异常: {account.status.value}"
        logger.debug(f"账户状态正常: account_id={account.account_id}")
        return True, "账户状态正常"

    @staticmethod
    def check_amount_positive(amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验金额正数: amount={amount}")
        if amount <= Decimal('0'):
            logger.warning(f"金额不合法: amount={amount}")
            return False, "金额必须大于零"
        logger.debug(f"金额校验通过: amount={amount}")
        return True, "金额校验通过"

    @staticmethod
    def check_balance_sufficient(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验余额充足: account_id={account.account_id}, available={account.available_balance}, required={amount}")
        if account.available_balance < amount:
            logger.warning(f"余额不足: account_id={account.account_id}, available={account.available_balance}, required={amount}")
            return False, f"可用余额不足: 可用{account.available_balance}, 需要{amount}"
        logger.debug(f"余额充足: account_id={account.account_id}")
        return True, "余额充足"

    @staticmethod
    def check_single_withdraw_limit(user_id: str, amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验单笔提现限额: user_id={user_id}, amount={amount}")
        config = FundRepository.get_risk_config(user_id)
        if not config:
            config = RiskConfig(user_id)
            logger.debug(f"使用默认风控配置: user_id={user_id}")
        
        if not config.enabled:
            logger.debug(f"风控未启用: user_id={user_id}")
            return True, "风控未启用"
        
        logger.debug(f"单笔限额配置: limit={config.single_withdraw_limit}, amount={amount}")
        if amount > config.single_withdraw_limit:
            logger.warning(f"单笔提现超限: user_id={user_id}, amount={amount}, limit={config.single_withdraw_limit}")
            return False, f"单笔提现超限: 限额{config.single_withdraw_limit}, 当前{amount}"
        logger.debug(f"单笔限额校验通过: user_id={user_id}")
        return True, "单笔限额校验通过"

    @staticmethod
    def check_daily_withdraw_limit(account_id: str, user_id: str, amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验单日提现限额: account_id={account_id}, user_id={user_id}, amount={amount}")
        config = FundRepository.get_risk_config(user_id)
        if not config:
            config = RiskConfig(user_id)
            logger.debug(f"使用默认风控配置: user_id={user_id}")
        
        if not config.enabled:
            logger.debug(f"风控未启用: user_id={user_id}")
            return True, "风控未启用"
        
        today_withdraw = FundRepository.get_daily_withdraw_total(account_id, datetime.now())
        logger.debug(f"今日已提现: {today_withdraw}, 限额: {config.daily_withdraw_limit}, 本次: {amount}")
        
        if today_withdraw + amount > config.daily_withdraw_limit:
            logger.warning(f"单日提现超限: account_id={account_id}, today_withdraw={today_withdraw}, amount={amount}, limit={config.daily_withdraw_limit}")
            return False, f"单日提现超限: 今日已提现{today_withdraw}, 限额{config.daily_withdraw_limit}"
        logger.debug(f"单日限额校验通过: account_id={account_id}")
        return True, "单日限额校验通过"

    @staticmethod
    def check_freeze_amount(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验冻结金额: account_id={account.account_id}, amount={amount}, available={account.available_balance}")
        if amount <= Decimal('0'):
            logger.warning(f"冻结金额不合法: amount={amount}")
            return False, "冻结金额必须大于零"
        if account.available_balance < amount:
            logger.warning(f"冻结余额不足: account_id={account.account_id}, available={account.available_balance}, freeze={amount}")
            return False, f"可用余额不足: 可用{account.available_balance}, 冻结{amount}"
        logger.debug(f"冻结校验通过: account_id={account.account_id}")
        return True, "冻结校验通过"

    @staticmethod
    def check_unfreeze_amount(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.debug(f"校验解冻金额: account_id={account.account_id}, amount={amount}, frozen={account.frozen_balance}")
        if amount <= Decimal('0'):
            logger.warning(f"解冻金额不合法: amount={amount}")
            return False, "解冻金额必须大于零"
        if account.frozen_balance < amount:
            logger.warning(f"解冻余额不足: account_id={account.account_id}, frozen={account.frozen_balance}, unfreeze={amount}")
            return False, f"冻结余额不足: 冻结{account.frozen_balance}, 解冻{amount}"
        logger.debug(f"解冻校验通过: account_id={account.account_id}")
        return True, "解冻校验通过"

    @staticmethod
    def validate_deposit(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.info(f"开始入金校验: account_id={account.account_id}, amount={amount}")
        checks = [
            RiskControl.check_account_status(account),
            RiskControl.check_amount_positive(amount)
        ]
        for i, (success, message) in enumerate(checks):
            if not success:
                logger.info(f"入金校验失败[{i+1}]: {message}")
                return False, message
        logger.info(f"入金校验通过: account_id={account.account_id}")
        return True, "入金校验通过"

    @staticmethod
    def validate_withdraw(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.info(f"开始出金校验: account_id={account.account_id}, amount={amount}")
        checks = [
            RiskControl.check_account_status(account),
            RiskControl.check_amount_positive(amount),
            RiskControl.check_balance_sufficient(account, amount),
            RiskControl.check_single_withdraw_limit(account.user_id, amount),
            RiskControl.check_daily_withdraw_limit(account.account_id, account.user_id, amount)
        ]
        for i, (success, message) in enumerate(checks):
            if not success:
                logger.info(f"出金校验失败[{i+1}]: {message}")
                return False, message
        logger.info(f"出金校验通过: account_id={account.account_id}")
        return True, "出金校验通过"

    @staticmethod
    def validate_freeze(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.info(f"开始冻结校验: account_id={account.account_id}, amount={amount}")
        checks = [
            RiskControl.check_account_status(account),
            RiskControl.check_freeze_amount(account, amount)
        ]
        for i, (success, message) in enumerate(checks):
            if not success:
                logger.info(f"冻结校验失败[{i+1}]: {message}")
                return False, message
        logger.info(f"冻结校验通过: account_id={account.account_id}")
        return True, "冻结校验通过"

    @staticmethod
    def validate_unfreeze(account: FundAccount, amount: Decimal) -> Tuple[bool, str]:
        logger.info(f"开始解冻校验: account_id={account.account_id}, amount={amount}")
        checks = [
            RiskControl.check_account_status(account),
            RiskControl.check_unfreeze_amount(account, amount)
        ]
        for i, (success, message) in enumerate(checks):
            if not success:
                logger.info(f"解冻校验失败[{i+1}]: {message}")
                return False, message
        logger.info(f"解冻校验通过: account_id={account.account_id}")
        return True, "解冻校验通过"