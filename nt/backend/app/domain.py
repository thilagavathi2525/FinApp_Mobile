from fastapi import Header, HTTPException
from decimal import Decimal

DEMO_USERS = {
    "superadmin@nt.demo": {"password":"NT@123","role":"SUPER_ADMIN","tenant_id":"platform","name":"Platform Super Admin"},
    "admin@nt.demo": {"password":"NT@123","role":"ADMIN","tenant_id":"tenant-nt","name":"Anitha R"},
    "ta@nt.demo": {"password":"NT@123","role":"TRAVEL_AGENT","tenant_id":"tenant-nt","name":"Manoj T","agent_id":"ta-001"},
    "owner@nt.demo": {"password":"NT@123","role":"ADMIN","tenant_id":"tenant-nt","name":"Nagendran G"},
}

class Actor:
    def __init__(self, role: str, tenant_id: str, name: str, agent_id: str | None = None):
        self.role = role
        self.tenant_id = tenant_id
        self.name = name
        self.agent_id = agent_id

def require_actor(authorization: str | None = Header(None), x_tenant_id: str | None = Header(None, alias="X-Tenant-ID")) -> Actor:
    if not authorization:
        raise HTTPException(401, "Authentication required")
    token = authorization.removeprefix("Bearer ").strip()
    if not token.startswith("demo-"):
        raise HTTPException(401, "Invalid or expired token")
    role = "ADMIN"
    tenant_id = x_tenant_id or "tenant-nt"
    agent_id = None
    if "superadmin" in token:
        role, tenant_id = "SUPER_ADMIN", "platform"
    elif "ta" in token:
        role, tenant_id, agent_id = "TRAVEL_AGENT", tenant_id or "tenant-nt", "ta-001"
    return Actor(role, tenant_id, "Demo User", agent_id)

def require_roles(actor: Actor, *roles: str):
    if actor.role not in roles:
        raise HTTPException(403, "Operation is not permitted for this role")

def decimal2(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))
