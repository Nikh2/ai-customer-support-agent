from app.database import connect
from app.schemas import OrderLookupInput, EligibilityInput, TicketUpdateInput

def lookup_order(payload: dict):
    data = OrderLookupInput.model_validate(payload)
    with connect() as con:
        row = con.execute("SELECT * FROM orders WHERE order_id=?", (data.order_id,)).fetchone()
    return dict(row) if row else {"error": "Order not found"}

def check_eligibility(payload: dict):
    data = EligibilityInput.model_validate(payload)
    with connect() as con:
        row = con.execute("SELECT * FROM orders WHERE order_id=?", (data.order_id,)).fetchone()
    if not row:
        return {"eligible": False, "reason": "Order not found"}
    order = dict(row)
    eligible = data.request_type == "return" and order["status"] == "delivered" and order["delivered_days_ago"] <= 7
    if data.request_type in ("refund", "replacement"):
        eligible = order["status"] == "delivered" and order["delivered_days_ago"] <= 7
    return {"eligible": eligible, "request_type": data.request_type,
            "reason": "Within the 7-day support window" if eligible else "Does not meet the demo 7-day policy"}

def update_ticket(payload: dict, confirmed: bool = False):
    # State-changing action requires explicit confirmation.
    if not confirmed:
        return {"confirmation_required": True, "message": "Confirm before updating this ticket."}
    data = TicketUpdateInput.model_validate(payload)
    with connect() as con:
        cur = con.execute("UPDATE tickets SET status=?, note=? WHERE ticket_id=?",
                          (data.status, data.note, data.ticket_id))
        if cur.rowcount == 0:
            return {"error": "Ticket not found"}
    return {"updated": True, "ticket_id": data.ticket_id, "status": data.status}
