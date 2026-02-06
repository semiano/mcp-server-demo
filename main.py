import os
import time
import uuid
from typing import Any, Dict, List

from mcp.server.fastmcp import FastMCP

# Get port from environment variable, default to 3000
port = int(os.getenv("PORT", 3000))

mcp = FastMCP(
    name="SEM-Demo-MCP-Server",
    host="0.0.0.0",
    port=port,
    stateless_http=True
)

# ----------------------------
# Mock data (deterministic)
# ----------------------------

SHIPMENTS: Dict[str, Dict[str, Any]] = {
    "RYD-104992": {
        "shipment_id": "RYD-104992",
        "status": "In Transit",
        "carrier": "Ryder Dedicated",
        "planned_eta": "2026-02-06",
        "current_eta": "2026-02-07",
        "last_scan": "2026-02-05T08:12:00Z",
        "last_location": "Allentown, PA",
        # PII-ish fields (only return when verified=True)
        "destination_name": "ACME Distribution - Edison DC",
        "destination_address": "100 Example Rd, Edison, NJ 08817",
        "receiver_contact": "shipping-dock@acme.example",
        # For simple verification demos
        "po_last4": "7731",
        "authorized_email_domain": "acme.example",
    },
    "RYD-200155": {
        "shipment_id": "RYD-200155",
        "status": "At Facility",
        "carrier": "Ryder Linehaul",
        "planned_eta": "2026-02-05",
        "current_eta": "2026-02-05",
        "last_scan": "2026-02-05T06:40:00Z",
        "last_location": "Newark, NJ",
        "destination_name": "Beta Retail - Newark",
        "destination_address": "55 Market St, Newark, NJ 07102",
        "receiver_contact": "dock@beta.example",
        "po_last4": "1299",
        "authorized_email_domain": "beta.example",
    },
}

TRACKING_EVENTS: Dict[str, List[Dict[str, Any]]] = {
    "RYD-104992": [
        {"timestamp": "2026-02-04T18:05:00Z", "location": "Harrisburg, PA", "event": "Departed facility"},
        {"timestamp": "2026-02-05T01:22:00Z", "location": "Allentown, PA", "event": "Arrived at facility"},
        {"timestamp": "2026-02-05T08:12:00Z", "location": "Allentown, PA", "event": "Processed at facility"},
    ],
    "RYD-200155": [
        {"timestamp": "2026-02-05T02:10:00Z", "location": "Secaucus, NJ", "event": "Departed facility"},
        {"timestamp": "2026-02-05T06:40:00Z", "location": "Newark, NJ", "event": "Arrived at facility"},
    ],
}

EXCEPTIONS: Dict[str, Dict[str, Any]] = {
    "RYD-104992": {
        "shipment_id": "RYD-104992",
        "primary_cause": "facility_delay",
        "code": "ABE-INB-BACKLOG",
        "details": "Inbound backlog at ABE terminal caused a one-day slip.",
        "confidence": 0.77,
        "recommended_actions": [
            {"action": "offer_callback", "priority": "high", "why": "Customer requested updated expectations."},
            {"action": "create_case", "priority": "medium", "why": "Track exception through resolution."},
            {"action": "notify_ops", "priority": "medium", "why": "Ask terminal ops for expedite review."},
        ],
    },
    "RYD-200155": {
        "shipment_id": "RYD-200155",
        "primary_cause": "unknown",
        "code": "",
        "details": "No exception currently on file.",
        "confidence": 0.45,
        "recommended_actions": [
            {"action": "offer_callback", "priority": "low", "why": "Shipment appears on schedule."},
        ],
    },
}

# In-memory "case store" (demo-only; stateless_http means don't depend on persistence)
CASES: Dict[str, Dict[str, Any]] = {}


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _require_shipment(shipment_id: str) -> Dict[str, Any]:
    shipment_id = (shipment_id or "").strip()
    if not shipment_id:
        raise ValueError("shipment_id is required")

    shipment = SHIPMENTS.get(shipment_id)
    if not shipment:
        raise ValueError(f"Unknown shipment_id: {shipment_id}")
    return shipment


# ----------------------------
# Tools: Retrieval
# ----------------------------

@mcp.tool()
def get_shipment_summary(shipment_id: str, verified: bool = False) -> Dict[str, Any]:
    """
    Return a normalized shipment summary.
    If verified=False, suppress PII fields like destination_address and receiver_contact.
    """
    s = _require_shipment(shipment_id)

    base: Dict[str, Any] = {
        "shipment_id": s["shipment_id"],
        "status": s["status"],
        "carrier": s["carrier"],
        "planned_eta": s["planned_eta"],
        "current_eta": s["current_eta"],
        "last_scan": s["last_scan"],
        "last_location": s["last_location"],
        "destination_name": s.get("destination_name", ""),
        "privacy": {
            "verified": bool(verified),
            "has_pii": True,
            "pii_fields_present": ["destination_address", "receiver_contact"],
        },
    }

    if verified:
        base["destination_address"] = s.get("destination_address", "")
        base["receiver_contact"] = s.get("receiver_contact", "")

    return base


@mcp.tool()
def get_tracking_events(shipment_id: str) -> List[Dict[str, Any]]:
    """Return tracking scan events for a shipment."""
    _require_shipment(shipment_id)
    return TRACKING_EVENTS.get(shipment_id.strip(), [])


@mcp.tool()
def get_exception_details(shipment_id: str) -> Dict[str, Any]:
    """Return exception/delay details (if any) for a shipment."""
    _require_shipment(shipment_id)
    shipment_id = shipment_id.strip()

    return EXCEPTIONS.get(
        shipment_id,
        {
            "shipment_id": shipment_id,
            "primary_cause": "unknown",
            "code": "",
            "details": "No exception data available.",
            "confidence": 0.2,
            "recommended_actions": [],
        },
    )


# ----------------------------
# Tools: Actions / Side effects
# ----------------------------

@mcp.tool()
def create_case(
    shipment_id: str,
    issue_type: str,
    description: str,
    priority: str = "medium",
) -> Dict[str, Any]:
    """Create a mock customer service case for tracking/escalation."""
    _require_shipment(shipment_id)

    issue_type = (issue_type or "").strip()
    description = (description or "").strip()
    priority = (priority or "medium").strip()

    if not issue_type:
        raise ValueError("issue_type is required")
    if not description:
        raise ValueError("description is required")

    case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
    payload = {
        "case_id": case_id,
        "shipment_id": shipment_id.strip(),
        "issue_type": issue_type,
        "description": description,
        "priority": priority,
        "created_at": _now_iso(),
        "status": "open",
    }
    CASES[case_id] = payload
    return payload


@mcp.tool()
def notify_ops(severity: str, message: str, shipment_id: str = "") -> Dict[str, Any]:
    """
    Mock notifying ops (e.g., Teams message, email).
    Returns a notification receipt.

    Note: shipment_id is a string (NOT nullable) to satisfy Foundry MCP tool schema validation.
    Pass "" if not applicable.
    """
    severity = (severity or "").strip()
    message = (message or "").strip()
    shipment_id = (shipment_id or "").strip()

    if not severity:
        raise ValueError("severity is required")
    if not message:
        raise ValueError("message is required")

    notif_id = f"OPS-{uuid.uuid4().hex[:8].upper()}"
    return {
        "notification_id": notif_id,
        "severity": severity,
        "shipment_id": shipment_id,  # may be ""
        "message": message,
        "sent_at": _now_iso(),
        "channel": "teams-mock",
        "status": "sent",
    }


@mcp.tool()
def send_customer_update(channel: str, destination: str, message: str) -> Dict[str, Any]:
    """
    Mock sending a customer update by email/sms/phone.
    This does NOT actually send anything; it returns a receipt object.
    """
    channel = (channel or "").strip()
    destination = (destination or "").strip()
    message = (message or "").strip()

    if not channel:
        raise ValueError("channel is required")
    if not destination:
        raise ValueError("destination is required")
    if not message:
        raise ValueError("message is required")

    msg_id = f"MSG-{uuid.uuid4().hex[:8].upper()}"
    preview = message[:200] + ("..." if len(message) > 200 else "")

    return {
        "message_id": msg_id,
        "channel": channel,
        "destination": destination,
        "message_preview": preview,
        "sent_at": _now_iso(),
        "status": "sent",
    }


# ----------------------------
# Tool: Verification (NO nullable inputs)
# ----------------------------

@mcp.tool()
def verify_customer(shipment_id: str, po_last4: str = "", email: str = "") -> Dict[str, Any]:
    """
    Demo-only verification. Returns verified=true if:
    - po_last4 matches the shipment's stored po_last4, OR
    - email domain matches shipment's authorized_email_domain

    NOTE: po_last4 and email are strings (NOT nullable) to satisfy Foundry MCP schema validation.
    Pass "" when unknown.
    """
    s = _require_shipment(shipment_id)

    po_last4 = (po_last4 or "").strip()
    email = (email or "").strip().lower()

    verified = False
    reasons: List[str] = []

    if po_last4 and po_last4 == (s.get("po_last4") or ""):
        verified = True
        reasons.append("po_last4_match")

    if email and "@" in email:
        domain = email.split("@", 1)[1].strip().lower()
        if domain == (s.get("authorized_email_domain") or "").lower():
            verified = True
            reasons.append("email_domain_match")

    return {
        "shipment_id": s["shipment_id"],
        "verified": verified,
        "reasons": reasons,
        "requested_at": _now_iso(),
    }


if __name__ == "__main__":
    print(f"Starting MCP server on port {port}")
    print(f"MCP endpoint available at: http://localhost:{port}/mcp")
    mcp.run(transport="streamable-http")
