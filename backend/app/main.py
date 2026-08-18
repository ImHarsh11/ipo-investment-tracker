from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from .config import settings
from .database import Base, engine, get_db
from .models import Account, Allotment, Application, IPO
from .schemas import AccountCreate, AccountRead, AllotmentCreate, AllotmentRead, ApplicationCreate, ApplicationRead, DashboardResponse, IPOCreate, IPORead
from .seed import seed
from .services import dashboard

app = FastAPI(title="IPO Tracker API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    with next(get_db()) as db: seed(db)

def one_or_404(item, name: str):
    if item is None: raise HTTPException(status_code=404, detail=f"{name} not found")
    return item

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/api/ipos", response_model=list[IPORead])
def list_ipos(db: Session = Depends(get_db)): return db.scalars(select(IPO).order_by(IPO.opening_date.desc())).all()
@app.post("/api/ipos", response_model=IPORead, status_code=201)
def create_ipo(payload: IPOCreate, db: Session = Depends(get_db)):
    item = IPO(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item
@app.get("/api/ipos/{ipo_id}", response_model=IPORead)
def get_ipo(ipo_id: int, db: Session = Depends(get_db)): return one_or_404(db.get(IPO, ipo_id), "IPO")

@app.get("/api/accounts", response_model=list[AccountRead])
def list_accounts(db: Session = Depends(get_db)): return db.scalars(select(Account).order_by(Account.display_name)).all()
@app.post("/api/accounts", response_model=AccountRead, status_code=201)
def create_account(payload: AccountCreate, db: Session = Depends(get_db)):
    item = Account(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item
@app.get("/api/accounts/{account_id}", response_model=AccountRead)
def get_account(account_id: int, db: Session = Depends(get_db)): return one_or_404(db.get(Account, account_id), "Account")

@app.get("/api/applications", response_model=list[ApplicationRead])
def list_applications(db: Session = Depends(get_db)): return db.scalars(select(Application).options(joinedload(Application.ipo), joinedload(Application.account)).order_by(Application.application_date.desc())).unique().all()
@app.post("/api/applications", response_model=ApplicationRead, status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    one_or_404(db.get(IPO, payload.ipo_id), "IPO"); one_or_404(db.get(Account, payload.account_id), "Account")
    item = Application(**payload.model_dump()); db.add(item); db.commit(); return db.scalar(select(Application).options(joinedload(Application.ipo), joinedload(Application.account)).where(Application.id == item.id))
@app.get("/api/applications/{application_id}", response_model=ApplicationRead)
def get_application(application_id: int, db: Session = Depends(get_db)): return one_or_404(db.scalar(select(Application).options(joinedload(Application.ipo), joinedload(Application.account)).where(Application.id == application_id)), "Application")

@app.post("/api/allotments", response_model=AllotmentRead, status_code=201)
def create_allotment(payload: AllotmentCreate, db: Session = Depends(get_db)):
    application = one_or_404(db.get(Application, payload.application_id), "Application")
    application.status = payload.status
    item = Allotment(**payload.model_dump()); db.add(item); db.commit(); db.refresh(item); return item
@app.get("/api/dashboard", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db)): return dashboard(db)
