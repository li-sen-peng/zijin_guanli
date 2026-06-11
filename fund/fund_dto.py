from decimal import Decimal
from typing import Optional, List
from datetime import datetime

class TransactionResult:
    def __init__(self, success: bool, message: str, transaction_id: Optional[str] = None,
                 balance_after: Optional[Decimal] = None):
        self.success = success
        self.message = message
        self.transaction_id = transaction_id
        self.balance_after = balance_after

    def to_dict(self):
        return {
            'success': self.success,
            'message': self.message,
            'transaction_id': self.transaction_id,
            'balance_after': str(self.balance_after) if self.balance_after else None
        }

class DepositRequest:
    def __init__(self, account_id: str, amount: Decimal):
        self.account_id = account_id
        self.amount = amount

class WithdrawRequest:
    def __init__(self, account_id: str, amount: Decimal):
        self.account_id = account_id
        self.amount = amount

class FreezeRequest:
    def __init__(self, account_id: str, amount: Decimal, order_id: str):
        self.account_id = account_id
        self.amount = amount
        self.order_id = order_id

class UnfreezeRequest:
    def __init__(self, account_id: str, amount: Decimal, order_id: str):
        self.account_id = account_id
        self.amount = amount
        self.order_id = order_id

class TransactionQueryRequest:
    def __init__(self, account_id: str, start_time: Optional[datetime] = None,
                 end_time: Optional[datetime] = None, transaction_type: Optional[str] = None):
        self.account_id = account_id
        self.start_time = start_time
        self.end_time = end_time
        self.transaction_type = transaction_type

class AccountResponse:
    def __init__(self, account_id: str, user_id: str, available_balance: Decimal,
                 frozen_balance: Decimal, total_assets: Decimal, currency: str, status: str):
        self.account_id = account_id
        self.user_id = user_id
        self.available_balance = available_balance
        self.frozen_balance = frozen_balance
        self.total_assets = total_assets
        self.currency = currency
        self.status = status

    def to_dict(self):
        return {
            'account_id': self.account_id,
            'user_id': self.user_id,
            'available_balance': str(self.available_balance),
            'frozen_balance': str(self.frozen_balance),
            'total_assets': str(self.total_assets),
            'currency': self.currency,
            'status': self.status
        }

class TransactionResponse:
    def __init__(self, transaction_id: str, account_id: str, transaction_type: str,
                 amount: Decimal, balance_before: Decimal, balance_after: Decimal,
                 related_order_id: Optional[str], description: Optional[str],
                 status: str, created_at: datetime):
        self.transaction_id = transaction_id
        self.account_id = account_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.balance_before = balance_before
        self.balance_after = balance_after
        self.related_order_id = related_order_id
        self.description = description
        self.status = status
        self.created_at = created_at

    def to_dict(self):
        return {
            'transaction_id': self.transaction_id,
            'account_id': self.account_id,
            'type': self.transaction_type,
            'amount': str(self.amount),
            'balance_before': str(self.balance_before),
            'balance_after': str(self.balance_after),
            'related_order_id': self.related_order_id,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class TransactionListResponse:
    def __init__(self, transactions: List[TransactionResponse], total: int):
        self.transactions = transactions
        self.total = total

    def to_dict(self):
        return {
            'transactions': [t.to_dict() for t in self.transactions],
            'total': self.total
        }