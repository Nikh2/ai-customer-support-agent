import pytest
from app.database import init_db
from app.tools import lookup_order, check_eligibility, update_ticket

@pytest.fixture(autouse=True)
def setup_db():
    init_db()

def test_demo_order_lookup():
    result = lookup_order({"order_id":"ORD-1001"})
    assert result["item"] == "Wireless Headphones"

def test_return_eligibility():
    result = check_eligibility({"order_id":"ORD-1001","request_type":"return"})
    assert result["eligible"] is True

def test_ticket_update_requires_confirmation():
    result = update_ticket({"ticket_id":"TKT-2001","status":"resolved","note":"Resolved after confirmation"})
    assert result["confirmation_required"] is True
