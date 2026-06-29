from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.domain.models import Courier, Customer, Product, RoleEnum, Supplier, User
from app.infrastructure.database import SessionLocal


def run() -> None:
    db = SessionLocal()
    try:
        if not db.scalar(select(User).where(User.email == "admin@gmail.com")):
            db.add(User(email="admin@gmail.com", name="Administrador", role=RoleEnum.admin, hashed_password=hash_password("admin123")))
        if not db.scalar(select(Customer).where(Customer.document == "00000000000")):
            db.add(Customer(name="Cliente Balcao", document="00000000000", phone="11999999999", whatsapp="11999999999", address="Rua Central, 100", district="Centro", city="Sao Paulo", notes="Cliente padrao"))
        if not db.scalar(select(Supplier).where(Supplier.cnpj == "00000000000100")):
            db.add(Supplier(legal_name="Fornecedor Exemplo Ltda", trade_name="Bebidas Exemplo", cnpj="00000000000100", phone="1133333333", email="compras@example.com", address="Av. Industrial, 55"))
        if not db.scalar(select(Courier).where(Courier.cpf == "11111111111")):
            db.add(Courier(name="Entregador Padrao", cpf="11111111111", phone="11888888888", vehicle="Moto", plate="ABC1D23"))
        if not db.scalar(select(Product).where(Product.internal_code == "AGUA20")):
            db.add(Product(name="Agua Mineral 20L", internal_code="AGUA20", barcode="789000000001", category="Agua Mineral", line="Galao", brand="Fonte Azul", unit="UN", cost_price=Decimal("8.00"), sale_price=Decimal("14.00"), minimum_stock=Decimal("10"), current_stock=Decimal("35")))
        if not db.scalar(select(Product).where(Product.internal_code == "REFRI2L")):
            db.add(Product(name="Refrigerante Cola 2L", internal_code="REFRI2L", barcode="789000000002", category="Refrigerantes", line="PET", brand="Cola Boa", unit="UN", cost_price=Decimal("5.50"), sale_price=Decimal("9.00"), minimum_stock=Decimal("12"), current_stock=Decimal("48")))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    run()
