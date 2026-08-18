from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload
from . import models

ZERO = Decimal("0.00")


class IPODataProvider:
    """Future official/manual IPO information provider contract; not implemented in Milestone 1."""
    def list_ipos(self):
        raise NotImplementedError


def money(value: Decimal | None) -> Decimal:
    return (value or ZERO).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def dashboard(db: Session) -> dict:
    applications = db.scalars(select(models.Application).options(joinedload(models.Application.ipo), joinedload(models.Application.account))).unique().all()
    allotments = db.scalars(select(models.Allotment).options(joinedload(models.Allotment.application).joinedload(models.Application.ipo), joinedload(models.Allotment.application).joinedload(models.Application.account))).unique().all()
    sales = db.scalars(select(models.SellTransaction).options(joinedload(models.SellTransaction.holding))).all()
    invested = sum((money(a.amount_applied) for a in applications), ZERO)
    blocked = sum((money(a.amount_blocked) for a in applications if a.status in {models.ApplicationStatus.APPLIED, models.ApplicationStatus.ALLOTMENT_PENDING}), ZERO)
    realized = sum((money(s.realized_profit) for s in sales), ZERO)
    by_ipo, by_account = defaultdict(lambda: ZERO), defaultdict(lambda: ZERO)
    holding_costs = {s.holding_id: money(s.holding.average_cost) for s in sales if s.holding}
    for sale in sales:
        holding = sale.holding
        allotment = db.get(models.Allotment, holding.allotment_id) if holding else None
        if allotment:
            application = allotment.application or db.get(models.Application, allotment.application_id)
            by_ipo[application.ipo.ipo_name] += money(sale.realized_profit)
            by_account[application.account.display_name] += money(sale.realized_profit)
    def rows(mapping): return [{"name": key, "profit": money(value)} for key, value in mapping.items()]
    total_allotted = sum(1 for a in applications if a.status in {models.ApplicationStatus.ALLOTTED, models.ApplicationStatus.PARTIALLY_ALLOTTED})
    resolved = sum(1 for a in applications if a.status in {models.ApplicationStatus.ALLOTTED, models.ApplicationStatus.PARTIALLY_ALLOTTED, models.ApplicationStatus.NOT_ALLOTTED})
    return {
        "total_ipos": db.scalar(select(func.count(models.IPO.id))) or 0, "total_applications": len(applications), "total_accounts": db.scalar(select(func.count(models.Account.id))) or 0,
        "total_allotted_applications": total_allotted, "total_invested_capital": money(invested), "currently_blocked_capital": money(blocked), "realized_profit": money(realized), "unrealized_profit": ZERO,
        "overall_roi": money((realized / invested * 100) if invested else ZERO), "allotment_success_rate": money((Decimal(total_allotted) / resolved * 100) if resolved else ZERO),
        "recent_applications": applications[-5:][::-1], "upcoming_ipos": db.scalars(select(models.IPO).where(models.IPO.status.in_([models.IPOStatus.UPCOMING, models.IPOStatus.OPEN])).order_by(models.IPO.opening_date)).all(),
        "recent_allotments": allotments[-5:][::-1], "profit_by_ipo": rows(by_ipo), "profit_by_account": rows(by_account),
    }
