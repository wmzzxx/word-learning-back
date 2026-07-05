"""
支付网关抽象基类
定义统一的支付接口规范，实际网关（Mock/Alipay/WeChat）实现此接口
通过配置 DEFAULT_PAYMENT_GATEWAY 切换
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


@dataclass
class PaymentResult:
    """支付发起结果"""
    success: bool
    transaction_id: str | None = None
    pay_url: str | None = None
    qr_code: str | None = None
    message: str = ""


@dataclass
class PaymentCallback:
    """支付回调通知"""
    order_no: str
    status: PaymentStatus
    transaction_id: str
    paid_at: datetime | None = None
    raw_data: dict | None = None


class BasePaymentGateway(ABC):
    """支付网关抽象接口"""

    @property
    @abstractmethod
    def gateway_name(self) -> str:
        """网关标识：'mock' | 'alipay' | 'wechat'"""
        ...

    @abstractmethod
    async def create_order(
        self, order_no: str, amount: float, description: str
    ) -> PaymentResult:
        """创建支付订单，返回支付链接或二维码"""
        ...

    @abstractmethod
    async def query_payment(self, order_no: str) -> PaymentStatus:
        """查询支付状态"""
        ...

    @abstractmethod
    async def handle_callback(self, data: dict) -> PaymentCallback:
        """处理支付平台的异步回调通知"""
        ...

    @abstractmethod
    async def refund(
        self, order_no: str, amount: float | None = None
    ) -> PaymentResult:
        """退款"""
        ...
