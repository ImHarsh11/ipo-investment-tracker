import enum
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship as orm_relationship
from .database import Base


class IPOStatus(str, enum.Enum):
    UPCOMING = "UPCOMING"; OPEN = "OPEN"; CLOSED = "CLOSED"; ALLOTMENT_PENDING = "ALLOTMENT_PENDING"; ALLOTMENT_COMPLETED = "ALLOTMENT_COMPLETED"; LISTED = "LISTED"; COMPLETED = "COMPLETED"


class ApplicationStatus(str, enum.Enum):
    DRAFT = "DRAFT"; APPLIED = "APPLIED"; WITHDRAWN = "WITHDRAWN"; ALLOTMENT_PENDING = "ALLOTMENT_PENDING"; ALLOTTED = "ALLOTTED"; NOT_ALLOTTED = "NOT_ALLOTTED"; PARTIALLY_ALLOTTED = "PARTIALLY_ALLOTTED"


class BaseModel:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class Registrar(Base, BaseModel):
    __tablename__ = "registrars"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    website: Mapped[str | None] = mapped_column(String(500))
    ipos: Mapped[list["IPO"]] = orm_relationship(back_populates="registrar")


class IPO(Base, BaseModel):
    __tablename__ = "ipos"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_name: Mapped[str] = mapped_column(String(180), index=True)
    ipo_name: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    symbol: Mapped[str | None] = mapped_column(String(32))
    exchange: Mapped[str | None] = mapped_column(String(32))
    ipo_type: Mapped[str | None] = mapped_column(String(40))
    price_band_lower: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    price_band_upper: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    issue_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    lot_size: Mapped[int | None] = mapped_column(Integer)
    minimum_lots: Mapped[int | None] = mapped_column(Integer)
    issue_size: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    opening_date: Mapped[date | None] = mapped_column(Date)
    closing_date: Mapped[date | None] = mapped_column(Date)
    tentative_allotment_date: Mapped[date | None] = mapped_column(Date)
    tentative_refund_date: Mapped[date | None] = mapped_column(Date)
    tentative_demat_credit_date: Mapped[date | None] = mapped_column(Date)
    tentative_listing_date: Mapped[date | None] = mapped_column(Date)
    registrar_id: Mapped[int | None] = mapped_column(ForeignKey("registrars.id"))
    source_url: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[IPOStatus] = mapped_column(Enum(IPOStatus), default=IPOStatus.UPCOMING, index=True)
    registrar: Mapped[Registrar | None] = orm_relationship(back_populates="ipos")
    applications: Mapped[list["Application"]] = orm_relationship(back_populates="ipo")


class Account(Base, BaseModel):
    __tablename__ = "accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    display_name: Mapped[str] = mapped_column(String(100), index=True)
    relationship: Mapped[str | None] = mapped_column(String(80))
    broker: Mapped[str | None] = mapped_column(String(100))
    masked_identifier: Mapped[str | None] = mapped_column(String(100))
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    applications: Mapped[list["Application"]] = orm_relationship(back_populates="account")


class Application(Base, BaseModel):
    __tablename__ = "applications"
    __table_args__ = (Index("ix_applications_ipo_account", "ipo_id", "account_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ipo_id: Mapped[int] = mapped_column(ForeignKey("ipos.id"), nullable=False)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    application_reference: Mapped[str | None] = mapped_column(String(100), index=True)
    application_date: Mapped[date | None] = mapped_column(Date)
    lots_applied: Mapped[int] = mapped_column(Integer, default=1)
    shares_applied: Mapped[int] = mapped_column(Integer, default=0)
    amount_applied: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    amount_blocked: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), default=ApplicationStatus.DRAFT, index=True)
    notes: Mapped[str | None] = mapped_column(Text)
    ipo: Mapped[IPO] = orm_relationship(back_populates="applications")
    account: Mapped[Account] = orm_relationship(back_populates="applications")
    allotment: Mapped["Allotment | None"] = orm_relationship(back_populates="application", uselist=False)


class Allotment(Base, BaseModel):
    __tablename__ = "allotments"
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id"), unique=True, nullable=False)
    allotted_lots: Mapped[int] = mapped_column(Integer, default=0)
    allotted_shares: Mapped[int] = mapped_column(Integer, default=0)
    allotment_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    allotted_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), default=ApplicationStatus.ALLOTMENT_PENDING)
    shares_credited_date: Mapped[date | None] = mapped_column(Date)
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    refund_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    application: Mapped[Application] = orm_relationship(back_populates="allotment")


class Holding(Base, BaseModel):
    __tablename__ = "holdings"
    id: Mapped[int] = mapped_column(primary_key=True)
    allotment_id: Mapped[int] = mapped_column(ForeignKey("allotments.id"), unique=True)
    quantity: Mapped[int] = mapped_column(Integer)
    remaining_quantity: Mapped[int] = mapped_column(Integer)
    average_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    sales: Mapped[list["SellTransaction"]] = orm_relationship(back_populates="holding")


class SellTransaction(Base, BaseModel):
    __tablename__ = "sell_transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    holding_id: Mapped[int] = mapped_column(ForeignKey("holdings.id"))
    sell_date: Mapped[date] = mapped_column(Date)
    quantity: Mapped[int] = mapped_column(Integer)
    sell_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    gross_value: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    total_charges: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    net_proceeds: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    realized_profit: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    holding: Mapped[Holding] = orm_relationship(back_populates="sales")


class TransactionCharges(Base, BaseModel):
    __tablename__ = "transaction_charges"
    id: Mapped[int] = mapped_column(primary_key=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sell_transactions.id"), unique=True)
    brokerage: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    stt: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    exchange_charges: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    gst: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    sebi_charges: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    stamp_duty: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    other_charges: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
