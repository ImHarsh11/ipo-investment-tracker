from datetime import date
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Account, Allotment, Application, ApplicationStatus, Holding, IPO, IPOStatus, Registrar, SellTransaction


def seed(db: Session) -> None:
    if db.scalar(select(IPO.id).limit(1)):
        return
    registrar = Registrar(name="Sample Registrar Services", website="https://example.invalid")
    db.add(registrar); db.flush()
    ipos = [
        IPO(company_name="Example Technologies Limited", ipo_name="Example Technologies IPO", symbol="EXTECH", exchange="NSE", ipo_type="Mainboard", price_band_lower=Decimal("118"), price_band_upper=Decimal("124"), issue_price=Decimal("124"), lot_size=120, minimum_lots=1, opening_date=date(2026, 8, 25), closing_date=date(2026, 8, 28), tentative_listing_date=date(2026, 9, 4), registrar_id=registrar.id, status=IPOStatus.UPCOMING),
        IPO(company_name="Example Finance Limited", ipo_name="Example Finance IPO", symbol="EXFIN", exchange="BSE", ipo_type="Mainboard", price_band_lower=Decimal("85"), price_band_upper=Decimal("90"), issue_price=Decimal("90"), lot_size=160, minimum_lots=1, opening_date=date(2026, 8, 10), closing_date=date(2026, 8, 13), tentative_listing_date=date(2026, 8, 20), registrar_id=registrar.id, status=IPOStatus.LISTED),
        IPO(company_name="Example Consumer Limited", ipo_name="Example Consumer IPO", symbol="EXCON", exchange="NSE", ipo_type="SME", price_band_lower=Decimal("72"), price_band_upper=Decimal("76"), issue_price=Decimal("76"), lot_size=200, minimum_lots=1, opening_date=date(2026, 9, 2), closing_date=date(2026, 9, 5), registrar_id=registrar.id, status=IPOStatus.UPCOMING),
    ]
    accounts = [Account(display_name="Harsha", relationship="Self", broker="Sample Broker", masked_identifier="•••• 1024"), Account(display_name="Friend 1", relationship="Friend", broker="Sample Broker", masked_identifier="•••• 2816"), Account(display_name="Friend 2", relationship="Friend", broker="Sample Broker", masked_identifier="•••• 7590"), Account(display_name="Relative 1", relationship="Relative", broker="Sample Broker", masked_identifier="•••• 4682")]
    db.add_all(ipos + accounts); db.flush()
    apps = [
        Application(ipo_id=ipos[1].id, account_id=accounts[0].id, application_reference="SAMPLE-001", application_date=date(2026, 8, 11), lots_applied=1, shares_applied=160, amount_applied=Decimal("14400"), amount_blocked=Decimal("0"), status=ApplicationStatus.ALLOTTED),
        Application(ipo_id=ipos[1].id, account_id=accounts[1].id, application_reference="SAMPLE-002", application_date=date(2026, 8, 12), lots_applied=1, shares_applied=160, amount_applied=Decimal("14400"), amount_blocked=Decimal("0"), status=ApplicationStatus.NOT_ALLOTTED),
        Application(ipo_id=ipos[0].id, account_id=accounts[2].id, application_reference="SAMPLE-003", application_date=date(2026, 8, 25), lots_applied=1, shares_applied=120, amount_applied=Decimal("14880"), amount_blocked=Decimal("14880"), status=ApplicationStatus.APPLIED),
        Application(ipo_id=ipos[0].id, account_id=accounts[3].id, application_reference="SAMPLE-004", application_date=date(2026, 8, 25), lots_applied=1, shares_applied=120, amount_applied=Decimal("14880"), amount_blocked=Decimal("14880"), status=ApplicationStatus.ALLOTMENT_PENDING),
    ]
    db.add_all(apps); db.flush()
    allotment = Allotment(application_id=apps[0].id, allotted_lots=1, allotted_shares=160, allotment_price=Decimal("90"), allotted_amount=Decimal("14400"), status=ApplicationStatus.ALLOTTED, shares_credited_date=date(2026, 8, 19), refund_amount=Decimal("0"))
    db.add(allotment); db.flush()
    holding = Holding(allotment_id=allotment.id, quantity=160, remaining_quantity=0, average_cost=Decimal("90")); db.add(holding); db.flush()
    db.add(SellTransaction(holding_id=holding.id, sell_date=date(2026, 8, 21), quantity=160, sell_price=Decimal("108"), gross_value=Decimal("17280"), total_charges=Decimal("35"), net_proceeds=Decimal("17245"), realized_profit=Decimal("2845")))
    db.commit()
