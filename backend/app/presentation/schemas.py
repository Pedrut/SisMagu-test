from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.models import (
    AccountKind,
    AccountStatus,
    CashStatus,
    FinancialType,
    MovementType,
    OrderStatus,
    RoleEnum,
)


class Page(BaseModel):
    items: list
    total: int
    page: int
    size: int


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Login(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str = Field(min_length=6)
    role: RoleEnum


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    name: str
    role: RoleEnum
    is_active: bool


class CustomerBase(BaseModel):
    name: str
    document: str
    phone: str | None = None
    whatsapp: str | None = None
    address: str
    district: str
    city: str
    notes: str | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerRead(CustomerBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class SupplierBase(BaseModel):
    legal_name: str
    trade_name: str | None = None
    cnpj: str
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None


class SupplierCreate(SupplierBase):
    pass


class SupplierRead(SupplierBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CourierBase(BaseModel):
    name: str
    cpf: str
    phone: str | None = None
    vehicle: str | None = None
    plate: str | None = None
    is_active: bool = True


class CourierCreate(CourierBase):
    pass


class CourierRead(CourierBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductBase(BaseModel):
    name: str
    internal_code: str
    barcode: str | None = None
    category: str
    line: str | None = None
    brand: str | None = None
    unit: str
    cost_price: Decimal
    sale_price: Decimal
    minimum_stock: Decimal = Decimal("0")
    is_active: bool = True


class ProductCreate(ProductBase):
    current_stock: Decimal = Decimal("0")


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    current_stock: Decimal


class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: MovementType
    quantity: Decimal = Field(gt=0)
    unit_cost: Decimal | None = None
    description: str | None = None


class StockMovementRead(StockMovementCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: Decimal = Field(gt=0)


class OrderCreate(BaseModel):
    customer_id: int
    courier_id: int | None = None
    payment_method: str
    items: list[OrderItemCreate]


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    quantity: Decimal
    unit_price: Decimal
    total: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    courier_id: int | None
    status: OrderStatus
    payment_method: str
    total: Decimal
    created_at: datetime
    delivered_at: datetime | None
    items: list[OrderItemRead] = []


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class CashRegisterCreate(BaseModel):
    opening_amount: Decimal


class CashRegisterClose(BaseModel):
    closing_amount: Decimal


class CashRegisterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    opening_amount: Decimal
    closing_amount: Decimal | None
    status: CashStatus
    opened_at: datetime
    closed_at: datetime | None


class FinancialMovementCreate(BaseModel):
    cash_register_id: int | None = None
    movement_type: FinancialType
    description: str
    amount: Decimal


class FinancialMovementRead(FinancialMovementCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class AccountCreate(BaseModel):
    kind: AccountKind
    description: str
    amount: Decimal
    due_date: date
    status: AccountStatus = AccountStatus.open


class AccountRead(AccountCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    paid_at: datetime | None


class DashboardRead(BaseModel):
    sales_today: Decimal
    sales_month: Decimal
    critical_stock: int
    pending_accounts: int
    open_orders: int
    top_products: list[dict]
    sales_evolution: list[dict]
