def test_seeded_ipo_and_account_reads(client):
    assert len(client.get("/api/ipos").json()) == 3
    assert len(client.get("/api/accounts").json()) == 4


def test_create_ipo_and_account(client):
    ipo = client.post("/api/ipos", json={"company_name": "Sample Energy Ltd", "ipo_name": "Sample Energy IPO", "price_band_lower": "50", "status": "UPCOMING"})
    assert ipo.status_code == 201
    account = client.post("/api/accounts", json={"display_name": "Test Account", "relationship": "Self"})
    assert account.status_code == 201
    assert client.get(f"/api/ipos/{ipo.json()['id']}").status_code == 200


def test_create_application_and_allotment(client):
    ipo_id = client.get("/api/ipos").json()[0]["id"]
    account_id = client.get("/api/accounts").json()[0]["id"]
    application = client.post("/api/applications", json={"ipo_id": ipo_id, "account_id": account_id, "lots_applied": 1, "shares_applied": 10, "amount_applied": "1000", "amount_blocked": "1000", "status": "APPLIED"})
    assert application.status_code == 201
    allotment = client.post("/api/allotments", json={"application_id": application.json()["id"], "allotted_lots": 1, "allotted_shares": 10, "allotted_amount": "1000", "status": "ALLOTTED"})
    assert allotment.status_code == 201
    assert client.get(f"/api/applications/{application.json()['id']}").json()["status"] == "ALLOTTED"


def test_financial_dashboard_calculations(client):
    payload = client.get("/api/dashboard").json()
    assert payload["total_applications"] == 4
    assert payload["total_allotted_applications"] == 1
    assert payload["total_invested_capital"] == "58560.00"
    assert payload["currently_blocked_capital"] == "29760.00"
    assert payload["realized_profit"] == "2845.00"
    assert payload["overall_roi"] == "4.86"
    assert payload["profit_by_ipo"][0]["profit"] == "2845.00"
    assert payload["profit_by_account"][0]["name"] == "Harsha"
