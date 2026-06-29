"""initial schema

Revision ID: 202606280001
Revises:
Create Date: 2026-06-28
"""

from alembic import op
import sqlalchemy as sa

revision = "202606280001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    role = sa.Enum(
        "admin",
        "manager",
        "attendant",
        "driver",
        name="roleenum",
    )

    order_status = sa.Enum(
        "pending",
        "separating",
        "on_route",
        "delivered",
        "cancelled",
        name="orderstatus",
    )

    movement_type = sa.Enum(
        "purchase",
        "sale",
        "loss",
        "breakage",
        "adjustment_in",
        "adjustment_out",
        name="movementtype",
    )

    account_kind = sa.Enum(
        "payable",
        "receivable",
        name="accountkind",
    )

    account_status = sa.Enum(
        "open",
        "paid",
        "cancelled",
        name="accountstatus",
    )

    cash_status = sa.Enum(
        "open",
        "closed",
        name="cashstatus",
    )

    financial_type = sa.Enum(
        "inflow",
        "outflow",
        "cash_withdrawal",
        "cash_supply",
        name="financialtype",
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", role, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("document", sa.String(20), nullable=False, unique=True),
        sa.Column("phone", sa.String(30)),
        sa.Column("whatsapp", sa.String(30)),
        sa.Column("address", sa.String(255), nullable=False),
        sa.Column("district", sa.String(80), nullable=False),
        sa.Column("city", sa.String(80), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("legal_name", sa.String(160), nullable=False),
        sa.Column("trade_name", sa.String(160)),
        sa.Column("cnpj", sa.String(20), nullable=False, unique=True),
        sa.Column("phone", sa.String(30)),
        sa.Column("email", sa.String(255)),
        sa.Column("address", sa.String(255)),
    )

    op.create_table(
        "couriers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("cpf", sa.String(20), nullable=False, unique=True),
        sa.Column("phone", sa.String(30)),
        sa.Column("vehicle", sa.String(80)),
        sa.Column("plate", sa.String(12)),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("internal_code", sa.String(50), nullable=False, unique=True),
        sa.Column("barcode", sa.String(80)),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("line", sa.String(80)),
        sa.Column("brand", sa.String(80)),
        sa.Column("unit", sa.String(20), nullable=False),
        sa.Column("cost_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("sale_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("minimum_stock", sa.Numeric(12, 3), nullable=False, server_default="0"),
        sa.Column("current_stock", sa.Numeric(12, 3), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    op.create_table(
        "stock_movements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id"), nullable=False),
        sa.Column("movement_type", movement_type, nullable=False),
        sa.Column("quantity", sa.Numeric(12, 3), nullable=False),
        sa.Column("unit_cost", sa.Numeric(12, 2)),
        sa.Column("description", sa.String(255)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("customer_id", sa.Integer(), sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("courier_id", sa.Integer(), sa.ForeignKey("couriers.id")),
        sa.Column("status", order_status, nullable=False),
        sa.Column("payment_method", sa.String(50), nullable=False),
        sa.Column("total", sa.Numeric(12, 2), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("delivered_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "order_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("order_id", sa.Integer(), sa.ForeignKey("orders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id"), nullable=False),
        sa.Column("quantity", sa.Numeric(12, 3), nullable=False),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("total", sa.Numeric(12, 2), nullable=False),
    )

    op.create_table(
        "cash_registers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("opened_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("closed_by_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("opening_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("closing_amount", sa.Numeric(12, 2)),
        sa.Column("status", cash_status, nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
    )

    op.create_table(
        "financial_movements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cash_register_id", sa.Integer(), sa.ForeignKey("cash_registers.id")),
        sa.Column("movement_type", financial_type, nullable=False),
        sa.Column("description", sa.String(255), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "accounts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", account_kind, nullable=False),
        sa.Column("description", sa.String(255), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("status", account_status, nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    for table in [
        "accounts",
        "financial_movements",
        "cash_registers",
        "order_items",
        "orders",
        "stock_movements",
        "products",
        "couriers",
        "suppliers",
        "customers",
        "users",
    ]:
        op.drop_table(table)

    for enum_name in [
        "financialtype",
        "cashstatus",
        "accountstatus",
        "accountkind",
        "movementtype",
        "orderstatus",
        "roleenum",
    ]:
        sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)