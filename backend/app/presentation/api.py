from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session, selectinload

from app.application.auth import authenticate_user, get_current_user, require_permission
from app.application.crud import apply_updates, get_or_404, paginate
from app.core.security import create_access_token, hash_password
from app.domain.models import (
    Account,
    AccountStatus,
    CashRegister,
    CashStatus,
    Customer,
    Courier,
    FinancialMovement,
    MovementType,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    StockMovement,
    Supplier,
    User,
)
from app.infrastructure.database import get_db
from app.presentation.schemas import (
    AccountCreate,
    AccountRead,
    CashRegisterClose,
    CashRegisterCreate,
    CashRegisterRead,
    CourierCreate,
    CourierRead,
    CustomerCreate,
    CustomerRead,
    CustomerUpdate,
    DashboardRead,
    FinancialMovementCreate,
    FinancialMovementRead,
    Login,
    OrderCreate,
    OrderRead,
    OrderStatusUpdate,
    ProductCreate,
    ProductRead,
    StockMovementCreate,
    StockMovementRead,
    SupplierCreate,
    SupplierRead,
    Token,
    UserCreate,
    UserRead,
)

api_router = APIRouter(prefix="/api/v1")


@api_router.post("/auth/login", response_model=Token, tags=["auth"])
def login(payload: Login, db: Session = Depends(get_db)) -> Token:
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou senha invalidos")
    token = create_access_token(str(user.id), {"role": user.role.value})
    return Token(access_token=token)


@api_router.post("/auth/recover-password", tags=["auth"])
def recover_password(email: str) -> dict[str, str]:
    return {"message": f"Solicitacao de recuperacao registrada para {email}"}


@api_router.get("/users/me", response_model=UserRead, tags=["users"])
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@api_router.post("/users", response_model=UserRead, tags=["users"])
def create_user(payload: UserCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("*"))) -> User:
    user = User(email=payload.email, name=payload.name, role=payload.role, hashed_password=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@api_router.get("/customers", tags=["customers"])
def list_customers(q: str | None = None, page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    statement = select(Customer).order_by(Customer.name)
    if q:
        statement = statement.where(Customer.name.ilike(f"%{q}%") | Customer.document.ilike(f"%{q}%"))
    return paginate(db, statement, page, size)


@api_router.post("/customers", response_model=CustomerRead, tags=["customers"])
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> Customer:
    customer = Customer(**payload.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@api_router.get("/customers/{customer_id}", response_model=CustomerRead, tags=["customers"])
def get_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))) -> Customer:
    return get_or_404(db, Customer, customer_id)


@api_router.put("/customers/{customer_id}", response_model=CustomerRead, tags=["customers"])
def update_customer(customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> Customer:
    customer = apply_updates(get_or_404(db, Customer, customer_id), payload.model_dump())
    db.commit()
    db.refresh(customer)
    return customer


@api_router.delete("/customers/{customer_id}", status_code=204, tags=["customers"])
def delete_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> None:
    db.delete(get_or_404(db, Customer, customer_id))
    db.commit()


@api_router.get("/customers/{customer_id}/history", response_model=list[OrderRead], tags=["customers"])
def customer_history(customer_id: int, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))) -> list[Order]:
    return db.scalars(select(Order).options(selectinload(Order.items)).where(Order.customer_id == customer_id).order_by(Order.created_at.desc())).all()


def crud_routes(model, schema_read, tag: str):
    @api_router.get(f"/{tag}", tags=[tag])
    def list_items(q: str | None = None, page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
        statement = select(model).order_by(model.id.desc())
        if q and hasattr(model, "name"):
            statement = statement.where(model.name.ilike(f"%{q}%"))
        return paginate(db, statement, page, size)


@api_router.get("/suppliers", tags=["suppliers"])
def list_suppliers(page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    return paginate(db, select(Supplier).order_by(Supplier.legal_name), page, size)


@api_router.post("/suppliers", response_model=SupplierRead, tags=["suppliers"])
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> Supplier:
    item = Supplier(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@api_router.get("/couriers", tags=["couriers"])
def list_couriers(page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    return paginate(db, select(Courier).order_by(Courier.name), page, size)


@api_router.post("/couriers", response_model=CourierRead, tags=["couriers"])
def create_courier(payload: CourierCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> Courier:
    item = Courier(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@api_router.get("/products", tags=["products"])
def list_products(q: str | None = None, low_stock: bool = False, page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    statement = select(Product).order_by(Product.name)
    if q:
        statement = statement.where(Product.name.ilike(f"%{q}%") | Product.internal_code.ilike(f"%{q}%"))
    if low_stock:
        statement = statement.where(Product.current_stock <= Product.minimum_stock)
    return paginate(db, statement, page, size)


@api_router.post("/products", response_model=ProductRead, tags=["products"])
def create_product(payload: ProductCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> Product:
    item = Product(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@api_router.post("/stock/movements", response_model=StockMovementRead, tags=["stock"])
def create_stock_movement(payload: StockMovementCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("write"))) -> StockMovement:
    product = get_or_404(db, Product, payload.product_id)
    sign = Decimal("1") if payload.movement_type in {MovementType.purchase, MovementType.adjustment_in} else Decimal("-1")
    product.current_stock += sign * payload.quantity
    movement = StockMovement(**payload.model_dump())
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement


@api_router.get("/stock/movements", tags=["stock"])
def list_stock_movements(page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    return paginate(db, select(StockMovement).order_by(StockMovement.created_at.desc()), page, size)


@api_router.post("/orders", response_model=OrderRead, tags=["orders"])
def create_order(payload: OrderCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("orders"))) -> Order:
    customer = get_or_404(db, Customer, payload.customer_id)
    order = Order(customer_id=customer.id, courier_id=payload.courier_id, payment_method=payload.payment_method, status=OrderStatus.pending)
    total = Decimal("0")
    for item_payload in payload.items:
        product = get_or_404(db, Product, item_payload.product_id)
        if product.current_stock < item_payload.quantity:
            raise HTTPException(status_code=422, detail=f"Estoque insuficiente para {product.name}")
        item_total = product.sale_price * item_payload.quantity
        product.current_stock -= item_payload.quantity
        total += item_total
        order.items.append(OrderItem(product_id=product.id, quantity=item_payload.quantity, unit_price=product.sale_price, total=item_total))
        db.add(StockMovement(product_id=product.id, movement_type=MovementType.sale, quantity=item_payload.quantity, unit_cost=product.cost_price, description="Venda"))
    order.total = total
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@api_router.get("/orders", tags=["orders"])
def list_orders(status_filter: OrderStatus | None = Query(default=None, alias="status"), page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("read"))):
    statement = select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc())
    if status_filter:
        statement = statement.where(Order.status == status_filter)
    return paginate(db, statement, page, size)


@api_router.patch("/orders/{order_id}/status", response_model=OrderRead, tags=["orders"])
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db), _: User = Depends(require_permission("deliveries"))) -> Order:
    order = get_or_404(db, Order, order_id)
    order.status = payload.status
    if payload.status == OrderStatus.delivered:
        order.delivered_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(order)
    return order


@api_router.post("/cash-registers", response_model=CashRegisterRead, tags=["finance"])
def open_cash(payload: CashRegisterCreate, db: Session = Depends(get_db), current_user: User = Depends(require_permission("finance"))) -> CashRegister:
    cash = CashRegister(opened_by_id=current_user.id, opening_amount=payload.opening_amount, status=CashStatus.open)
    db.add(cash)
    db.commit()
    db.refresh(cash)
    return cash


@api_router.patch("/cash-registers/{cash_id}/close", response_model=CashRegisterRead, tags=["finance"])
def close_cash(cash_id: int, payload: CashRegisterClose, db: Session = Depends(get_db), current_user: User = Depends(require_permission("finance"))) -> CashRegister:
    cash = get_or_404(db, CashRegister, cash_id)
    cash.status = CashStatus.closed
    cash.closing_amount = payload.closing_amount
    cash.closed_by_id = current_user.id
    cash.closed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(cash)
    return cash


@api_router.post("/finance/movements", response_model=FinancialMovementRead, tags=["finance"])
def create_financial_movement(payload: FinancialMovementCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("finance"))) -> FinancialMovement:
    item = FinancialMovement(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@api_router.post("/accounts", response_model=AccountRead, tags=["finance"])
def create_account(payload: AccountCreate, db: Session = Depends(get_db), _: User = Depends(require_permission("finance"))) -> Account:
    item = Account(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@api_router.get("/accounts", tags=["finance"])
def list_accounts(page: int = 1, size: int = 20, db: Session = Depends(get_db), _: User = Depends(require_permission("finance"))):
    return paginate(db, select(Account).order_by(Account.due_date), page, size)


@api_router.get("/dashboard", response_model=DashboardRead, tags=["dashboard"])
def dashboard(db: Session = Depends(get_db), _: User = Depends(require_permission("dashboard"))) -> DashboardRead:
    today = date.today()
    sales_today = db.scalar(select(func.coalesce(func.sum(Order.total), 0)).where(func.date(Order.created_at) == today, Order.status != OrderStatus.cancelled)) or Decimal("0")
    sales_month = db.scalar(select(func.coalesce(func.sum(Order.total), 0)).where(extract("month", Order.created_at) == today.month, extract("year", Order.created_at) == today.year, Order.status != OrderStatus.cancelled)) or Decimal("0")
    critical_stock = db.scalar(select(func.count(Product.id)).where(Product.current_stock <= Product.minimum_stock)) or 0
    pending_accounts = db.scalar(select(func.count(Account.id)).where(Account.status == AccountStatus.open)) or 0
    open_orders = db.scalar(select(func.count(Order.id)).where(Order.status.in_([OrderStatus.pending, OrderStatus.separating, OrderStatus.on_route]))) or 0
    top_products_rows = db.execute(select(Product.name, func.sum(OrderItem.quantity).label("quantity")).join(OrderItem, Product.id == OrderItem.product_id).group_by(Product.name).order_by(func.sum(OrderItem.quantity).desc()).limit(5)).all()
    evolution_rows = db.execute(select(func.date(Order.created_at).label("day"), func.sum(Order.total).label("total")).group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at)).limit(30)).all()
    return DashboardRead(
        sales_today=sales_today,
        sales_month=sales_month,
        critical_stock=critical_stock,
        pending_accounts=pending_accounts,
        open_orders=open_orders,
        top_products=[{"name": row.name, "quantity": float(row.quantity)} for row in top_products_rows],
        sales_evolution=[{"day": str(row.day), "total": float(row.total)} for row in evolution_rows],
    )
