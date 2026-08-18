from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from .models import ApplicationStatus, IPOStatus


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IPOCreate(BaseModel):
    company_name: str = Field(min_length=2, max_length=180)
    ipo_name: str = Field(min_length=2, max_length=180)
    symbol: str | None = None; exchange: str | None = None; ipo_type: str | None = None
    price_band_lower: Decimal | None = Field(None, ge=0); price_band_upper: Decimal | None = Field(None, ge=0); issue_price: Decimal | None = Field(None, ge=0)
    lot_size: int | None = Field(None, gt=0); minimum_lots: int | None = Field(None, gt=0); issue_size: Decimal | None = Field(None, ge=0)
    opening_date: date | None = None; closing_date: date | None = None; tentative_allotment_date: date | None = None; tentative_refund_date: date | None = None; tentative_demat_credit_date: date | None = None; tentative_listing_date: date | None = None
    registrar_id: int | None = None; source_url: str | None = None; status: IPOStatus = IPOStatus.UPCOMING


class IPORead(IPOCreate, ORMModel):
    id: int; created_at: datetime; updated_at: datetime


class AccountCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=100)
    relationship: str | None = None; broker: str | None = None; masked_identifier: str | None = None; active: bool = True


class AccountRead(AccountCreate, ORMModel):
    id: int; created_at: datetime; updated_at: datetime


class ApplicationCreate(BaseModel):
    ipo_id: int; account_id: int; application_reference: str | None = None; application_date: date | None = None
    lots_applied: int = Field(1, gt=0); shares_applied: int = Field(0, ge=0)
    amount_applied: Decimal = Field(Decimal("0"), ge=0); amount_blocked: Decimal = Field(Decimal("0"), ge=0)
    status: ApplicationStatus = ApplicationStatus.DRAFT; notes: str | None = None


class ApplicationRead(ApplicationCreate, ORMModel):
    id: int; created_at: datetime; updated_at: datetime
    ipo: IPORead | None = None; account: AccountRead | None = None


class AllotmentCreate(BaseModel):
    application_id: int; allotted_lots: int = Field(0, ge=0); allotted_shares: int = Field(0, ge=0)
    allotment_price: Decimal | None = Field(None, ge=0); allotted_amount: Decimal = Field(Decimal("0"), ge=0)
    status: ApplicationStatus = ApplicationStatus.ALLOTMENT_PENDING; shares_credited_date: date | None = None
    refund_amount: Decimal = Field(Decimal("0"), ge=0); refund_date: date | None = None; notes: str | None = None


class AllotmentRead(AllotmentCreate, ORMModel):
    id: int; created_at: datetime; updated_at: datetime
    application: ApplicationRead | None = None


class DashboardMetric(BaseModel):
    label: str; value: Decimal | int; detail: str


class DashboardResponse(BaseModel):
    total_ipos: int; total_applications: int; total_accounts: int; total_allotted_applications: int
    total_invested_capital: Decimal; currently_blocked_capital: Decimal; realized_profit: Decimal; unrealized_profit: Decimal; overall_roi: Decimal; allotment_success_rate: Decimal
    recent_applications: list[ApplicationRead]; upcoming_ipos: list[IPORead]; recent_allotments: list[AllotmentRead]
    profit_by_ipo: list[dict]; profit_by_account: list[dict]
