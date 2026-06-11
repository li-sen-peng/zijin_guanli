from enum import Enum
from decimal import Decimal
from datetime import datetime
from typing import Optional

class TransactionType(Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"
    FREEZE = "FREEZE"
    UNFREEZE = "UNFREEZE"
    TRADE = "TRADE"

class AccountStatus(Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    LOCKED = "LOCKED"

class TransactionStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PENDING = "PENDING"

class FundAccount:
    def __init__(self, account_id: str, user_id: str, 
                 available_balance: Decimal = Decimal('0.0000'),
                 frozen_balance: Decimal = Decimal('0.0000'),
                 total_assets: Decimal = Decimal('0.0000'),
                 currency: str = 'CNY', status: AccountStatus = AccountStatus.ACTIVE,
                 created_at: Optional[datetime] = None, updated_at: Optional[datetime] = None):
        self.account_id = account_id
        self.user_id = user_id
        self.available_balance = available_balance
        self.frozen_balance = frozen_balance
        self.total_assets = total_assets
        self.currency = currency
        self.status = status
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    def to_dict(self):
        return {
            'account_id': self.account_id,
            'user_id': self.user_id,
            'available_balance': str(self.available_balance),
            'frozen_balance': str(self.frozen_balance),
            'total_assets': str(self.total_assets),
            'currency': self.currency,
            'status': self.status.value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class FundTransaction:
    def __init__(self, transaction_id: str, account_id: str, transaction_type: TransactionType,
                 amount: Decimal, balance_before: Decimal, balance_after: Decimal,
                 related_order_id: Optional[str] = None, description: Optional[str] = None,
                 status: TransactionStatus = TransactionStatus.PENDING,
                 created_at: Optional[datetime] = None,
                 stock_code: Optional[str] = None, stock_name: Optional[str] = None,
                 short_name: Optional[str] = None, price: Optional[str] = None,
                 quantity: Optional[str] = None, business_name: Optional[str] = None,
                 remaining_balance: Optional[str] = None, shareholder_code: Optional[str] = None,
                 currency: Optional[str] = None, remark: Optional[str] = None):
        self.transaction_id = transaction_id
        self.account_id = account_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.balance_before = balance_before
        self.balance_after = balance_after
        self.related_order_id = related_order_id
        self.description = description
        self.status = status
        self.created_at = created_at or datetime.now()
        self.stock_code = stock_code
        self.stock_name = stock_name
        self.short_name = short_name
        self.price = price
        self.quantity = quantity
        self.business_name = business_name
        self.remaining_balance = remaining_balance
        self.shareholder_code = shareholder_code
        self.currency = currency
        self.remark = remark
    
    def to_dict(self):
        return {
            'transaction_id': self.transaction_id,
            'account_id': self.account_id,
            'type': self.transaction_type.value,
            'amount': str(self.amount),
            'balance_before': str(self.balance_before),
            'balance_after': str(self.balance_after),
            'related_order_id': self.related_order_id,
            'description': self.description,
            'status': self.status.value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'short_name': self.short_name,
            'price': self.price,
            'quantity': self.quantity,
            'business_name': self.business_name,
            'remaining_balance': self.remaining_balance,
            'shareholder_code': self.shareholder_code,
            'currency': self.currency,
            'remark': self.remark
        }

class RiskConfig:
    def __init__(self, user_id: str, daily_withdraw_limit: Decimal = Decimal('100000.0000'),
                 single_withdraw_limit: Decimal = Decimal('50000.0000'),
                 max_position_ratio: Decimal = Decimal('0.3000'),
                 max_risk_ratio: Decimal = Decimal('0.8000'), enabled: bool = True):
        self.user_id = user_id
        self.daily_withdraw_limit = daily_withdraw_limit
        self.single_withdraw_limit = single_withdraw_limit
        self.max_position_ratio = max_position_ratio
        self.max_risk_ratio = max_risk_ratio
        self.enabled = enabled

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'daily_withdraw_limit': str(self.daily_withdraw_limit),
            'single_withdraw_limit': str(self.single_withdraw_limit),
            'max_position_ratio': str(self.max_position_ratio),
            'max_risk_ratio': str(self.max_risk_ratio),
            'enabled': self.enabled
        }