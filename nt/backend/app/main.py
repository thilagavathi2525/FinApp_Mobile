from fastapi import FastAPI, Header, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import date, datetime
import json, threading, uuid, os
from .domain import DEMO_USERS, Actor, require_actor, require_roles, decimal2

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
LOCK = threading.RLock()

app = FastAPI(title="NT Finance API", version="1.0.0", docs_url="/docs", openapi_url="/openapi.json")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def read_json(name):
    path = os.path.join(DATA_DIR, f"{name}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json(name, data):
    with LOCK:
        path = os.path.join(DATA_DIR, f"{name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

@app.middleware("http")
async def correlation(request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response

class LoginRequest(BaseModel):
    username: str
    password: str

class CustomerRequest(BaseModel):
    name: str
    phone: str
    alternative_phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    occupation: Optional[str] = None
    business_name: Optional[str] = None
    account_status: str = "ACTIVE"
    lifecycle_status: str = "ACTIVE"
    contact_status: str = "UNKNOWN"
    assigned_agent_id: Optional[str] = None
    notes: Optional[str] = None

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    alternative_phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    occupation: Optional[str] = None
    business_name: Optional[str] = None
    lifecycle_status: Optional[str] = None
    contact_status: Optional[str] = None
    assigned_agent_id: Optional[str] = None
    notes: Optional[str] = None

class RepaymentRequest(BaseModel):
    loan_id: str
    amount: str
    payment_date: date
    mode: str = "CASH"
    reference: Optional[str] = None

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "NT Finance API"}

@app.post("/api/v1/auth/login")
def login(body: LoginRequest):
    user = DEMO_USERS.get(body.username.lower())
    if not user or body.password != user["password"]:
        raise HTTPException(401, "Invalid demo credentials")
    suffix = "superadmin" if user["role"] == "SUPER_ADMIN" else ("ta" if user["role"] == "TRAVEL_AGENT" else "admin")
    return {"access_token": "demo-" + suffix + "-" + str(uuid.uuid4()), "token_type": "bearer", "role": user["role"], "tenant_id": user["tenant_id"], "name": user["name"], "otp": "428197"}

@app.get("/api/v1/me")
def me(actor: Actor = Depends(require_actor)):
    if actor.role == "SUPER_ADMIN":
        return {"id":"member-superadmin","name":"Platform Super Admin","role":"SUPER_ADMIN","tenant":{"id":"platform","name":"NT Platform"},"branches":[]}
    return {"id":"member-business","name":"Nagendran G","role":actor.role,"tenant":{"id":actor.tenant_id,"name":"Sri Lakshmi Finance"},"branches":[{"id":"branch-main","name":"Chennai Main"}]}

@app.get("/api/v1/dashboard")
def dashboard(as_of: date = date(2026,12,17), actor: Actor = Depends(require_actor)):
    customers = [c for c in read_json("customers") if c.get("tenant_id", "tenant-nt") == actor.tenant_id]
    loans = [l for l in read_json("loans") if l.get("tenant_id", "tenant-nt") == actor.tenant_id]
    installments = read_json("installments")
    repayments = read_json("repayments")
    allocations = read_json("payment_allocations")
    reversals = read_json("payment_reversals")
    reversed_ids = {r["repayment_id"] for r in reversals}
    net_principal = sum((Decimal(a["principal_amount"]) for a in allocations if a["repayment_id"] not in reversed_ids), Decimal("0"))
    active_loans = [l for l in loans if l["state"] == "OPEN"]
    overdue = [i for i in installments if i["loan_id"] in {l["id"] for l in active_loans} and i["due_date"] < as_of.isoformat() and Decimal(i["remaining_amount"]) > 0]
    today_due = [i for i in installments if i["due_date"] == as_of.isoformat()]
    today_repayments = [r for r in repayments if r["payment_date"] == as_of.isoformat() and r["id"] not in reversed_ids]
    financed = sum((Decimal(str(l["principal_disbursed"])) for l in loans), Decimal("0"))
    outstanding = sum((Decimal(str(l["outstanding_principal"])) for l in active_loans), Decimal("0"))
    overdue_amount = sum((Decimal(i["remaining_amount"]) for i in overdue), Decimal("0"))
    today_expected = sum((Decimal(i["required_amount"]) for i in today_due), Decimal("0"))
    today_actual = sum((Decimal(r["amount"]) for r in today_repayments), Decimal("0"))
    today_pending = sum((Decimal(i["remaining_amount"]) for i in today_due), Decimal("0"))
    return {"as_of":as_of.isoformat(),"total_financed":f"{financed:.2f}","principal_collected":f"{net_principal:.2f}","outstanding_principal":f"{outstanding:.2f}","overdue_amount":f"{overdue_amount:.2f}","today_expected":f"{today_expected:.2f}","today_actual":f"{today_actual:.2f}","today_pending":f"{today_pending:.2f}","active_customers":sum(c["account_status"]=="ACTIVE" for c in customers),"inactive_customers":sum(c["account_status"]=="INACTIVE" for c in customers),"unreachable_customers":sum(c["contact_status"]=="UNREACHABLE" for c in customers),"critical_risk_customers":sum(c["repayment_risk"]=="CRITICAL" for c in customers),"recent_transactions":today_repayments[:8],"upcoming_payments":today_due[:8]}

@app.get("/api/v1/customers")
def customers(search: str = "", status: str = "ALL", limit: int = 25, cursor: int = 0, actor: Actor = Depends(require_actor)):
    data = [c for c in read_json("customers") if c.get("tenant_id", "tenant-nt") == actor.tenant_id]
    if search:
        s = search.lower(); data = [c for c in data if s in c["name"].lower() or s in c["code"].lower() or s in c["phone"]]
    if status != "ALL": data = [c for c in data if c["account_status"] == status]
    return {"data":data[cursor:cursor+limit],"next_cursor":cursor+limit if cursor+limit<len(data) else None,"total":len(data)}

@app.get("/api/v1/customers/check-number")
def check_customer_number(phone: str, actor: Actor = Depends(require_actor)):
    normalized = phone.replace(" ", "").replace("-", "")
    found = next((c for c in read_json("customers") if c.get("tenant_id", "tenant-nt") == actor.tenant_id and c.get("phone") == normalized), None)
    return {"exists": bool(found), "customer": found}

@app.get("/api/v1/customers/{customer_id}")
def customer_detail(customer_id: str, actor: Actor = Depends(require_actor)):
    data = [c for c in read_json("customers") if c.get("tenant_id", "tenant-nt") == actor.tenant_id]
    found = next((c for c in data if c["id"] == customer_id), None)
    if not found: raise HTTPException(404, "Customer not found")
    loans = [l for l in read_json("loans") if l["customer_id"] == customer_id]
    return {**found,"loans":loans}

@app.post("/api/v1/customers")
def create_customer(body: CustomerRequest, actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT", "SUPER_ADMIN")
    if actor.role == "SUPER_ADMIN":
        raise HTTPException(403, "Super Admin cannot create business customer records")
    data = read_json("customers")
    tenant_data = [c for c in data if c.get("tenant_id", "tenant-nt") == actor.tenant_id]
    normalized = body.phone.replace(" ", "").replace("-", "")
    existing = next((c for c in tenant_data if c.get("phone") == normalized or c.get("phone") == body.phone), None)
    if existing:
        raise HTTPException(409, f"Customer already exists: {existing['code']}")
    code = f"CUS-{len(tenant_data)+1001}"
    item = {"id":"customer-"+str(uuid.uuid4()),"tenant_id":actor.tenant_id,"code":code,"name":body.name.strip(),"phone":normalized,"alternative_phone":body.alternative_phone,"email":body.email,"address":body.address,"occupation":body.occupation,"business_name":body.business_name,"account_status":body.account_status,"lifecycle_status":body.lifecycle_status,"contact_status":body.contact_status,"assigned_agent_id":body.assigned_agent_id or actor.agent_id,"repayment_risk":"NO_OPEN_LOAN","outstanding_principal":"0.00","overdue_amount":"0.00","overdue_instalments":0,"notes":body.notes,"created_by":actor.name}
    data.insert(0,item); write_json("customers",data)
    return item

@app.patch("/api/v1/customers/{customer_id}")
def update_customer(customer_id: str, body: CustomerUpdate, actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT")
    data = read_json("customers")
    found = next((c for c in data if c["id"] == customer_id and c.get("tenant_id", "tenant-nt") == actor.tenant_id), None)
    if not found:
        raise HTTPException(404, "Customer not found")
    if actor.role == "TRAVEL_AGENT" and found.get("assigned_agent_id") != actor.agent_id:
        raise HTTPException(403, "Customer is not assigned to this Travel Agent")
    updates = body.model_dump(exclude_unset=True)
    if "phone" in updates:
        normalized = updates["phone"].replace(" ", "").replace("-", "")
        duplicate = next((c for c in data if c["id"] != customer_id and c.get("tenant_id", "tenant-nt") == actor.tenant_id and c.get("phone") == normalized), None)
        if duplicate:
            raise HTTPException(409, "Another customer already uses this mobile number")
        updates["phone"] = normalized
    found.update(updates)
    found["updated_by"] = actor.name
    write_json("customers", data)
    return found

@app.get("/api/v1/loans")
def loans(customer_id: Optional[str]=None, actor: Actor = Depends(require_actor)):
    data = [l for l in read_json("loans") if l.get("tenant_id", "tenant-nt") == actor.tenant_id]
    if customer_id: data=[l for l in data if l["customer_id"]==customer_id]
    return {"data":data}

@app.get("/api/v1/loans/{loan_id}/schedule")
def schedule(loan_id: str, actor: Actor = Depends(require_actor)):
    data=[i for i in read_json("installments") if i["loan_id"]==loan_id]
    return {"data":data}

@app.post("/api/v1/repayments/preview")
def repayment_preview(body: RepaymentRequest, actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT")
    loans=read_json("loans"); loan=next((l for l in loans if l["id"]==body.loan_id),None)
    if not loan or loan.get("tenant_id", "tenant-nt") != actor.tenant_id: raise HTTPException(404,"Loan not found")
    amount=Decimal(body.amount)
    outstanding=Decimal(str(loan["outstanding_principal"]))
    if amount<=0 or amount>outstanding: raise HTTPException(422,"Payment exceeds outstanding principal")
    return {"preview_id":"preview-"+str(uuid.uuid4()),"loan_version":loan["version"],"allocations":[{"installment_id":"oldest-due","principal":f"{amount:.2f}","interest":"0.00"}],"outstanding_after":f"{outstanding-amount:.2f}","currency":"INR"}

@app.post("/api/v1/repayments")
def record_repayment(body: RepaymentRequest, idempotency_key: Optional[str]=Header(None, alias="Idempotency-Key"), actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT")
    if not idempotency_key: raise HTTPException(400,"Idempotency-Key required")
    repayments=read_json("repayments")
    existing=next((r for r in repayments if r.get("idempotency_key")==idempotency_key),None)
    if existing: return existing
    loans=read_json("loans"); loan=next((l for l in loans if l["id"]==body.loan_id),None)
    if not loan or loan.get("tenant_id", "tenant-nt") != actor.tenant_id: raise HTTPException(404,"Loan not found")
    amount=Decimal(body.amount); outstanding=Decimal(str(loan["outstanding_principal"]))
    if amount<=0 or amount>outstanding: raise HTTPException(422,"Payment exceeds outstanding principal")
    status = "CONFIRMED" if body.mode.upper() == "CASH" else "PENDING_VERIFICATION"
    payment={"id":"repayment-"+str(uuid.uuid4()),"tenant_id":loan.get("tenant_id", "tenant-nt"),"loan_id":body.loan_id,"customer_id":loan["customer_id"],"payment_date":body.payment_date.isoformat(),"amount":f"{amount:.2f}","mode":body.mode,"external_reference":body.reference,"idempotency_key":idempotency_key,"status":status,"actor":"demo-user"}
    if status == "CONFIRMED":
        repayments.insert(0,payment)
        installments = read_json("installments")
        remaining_payment = amount
        for installment in sorted([i for i in installments if i["loan_id"] == body.loan_id and Decimal(i["remaining_amount"]) > 0], key=lambda i: (i["due_date"], i["sequence"])):
            if remaining_payment <= 0:
                break
            remaining = Decimal(installment["remaining_amount"])
            applied = min(remaining, remaining_payment)
            installment["paid_amount"] = f"{Decimal(installment.get('paid_amount','0')) + applied:.2f}"
            installment["remaining_amount"] = f"{remaining-applied:.2f}"
            installment["status"] = "PAID" if remaining-applied == 0 else ("PARTIAL_OVERDUE" if installment["due_date"] < body.payment_date.isoformat() else "PARTIAL_UPCOMING")
            remaining_payment -= applied
        write_json("installments", installments)
        loan["outstanding_principal"]=f"{outstanding-amount:.2f}"; loan["version"]+=1
        if Decimal(loan["outstanding_principal"])==0:
            loan["state"]="CLOSED"
        allocations=read_json("payment_allocations")
        allocations.insert(0,{"repayment_id":payment["id"],"loan_id":body.loan_id,"principal_amount":f"{amount:.2f}","interest_amount":"0.00"})
        write_json("payment_allocations",allocations)
        customers=read_json("customers")
        customer=next((c for c in customers if c["id"]==loan["customer_id"]),None)
        if customer:
            customer["outstanding_principal"] = f"{max(Decimal(customer.get('outstanding_principal','0'))-amount, Decimal('0')):.2f}"
            write_json("customers",customers)
    else:
        repayments.insert(0,payment)
    write_json("repayments",repayments)
    write_json("loans",loans)
    return payment

@app.get("/api/v1/repayments")
def repayment_history(actor: Actor = Depends(require_actor)):
    data = [r for r in read_json("repayments") if r.get("tenant_id", "tenant-nt") == actor.tenant_id]
    if actor.role == "TRAVEL_AGENT":
        data = [r for r in data if r.get("actor") == "ta-001"]
    return {"data":data}

@app.get("/api/v1/followup-tasks")
def tasks(): return {"data":read_json("reminders")}

@app.get("/api/v1/notifications")
def notifications(): return {"data":read_json("notifications")}

class AssignmentRequest(BaseModel):
    customer_id: str
    agent_id: str
    reason: Optional[str] = None

@app.post("/api/v1/customer-assignments")
def assign_customer(body: AssignmentRequest, actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN")
    customers = read_json("customers")
    found = next((c for c in customers if c["id"] == body.customer_id and c.get("tenant_id", "tenant-nt") == actor.tenant_id), None)
    if not found:
        raise HTTPException(404, "Customer not found")
    previous = found.get("assigned_agent_id")
    found["assigned_agent_id"] = body.agent_id
    found["assignment_history"] = found.get("assignment_history", []) + [{"from":previous,"to":body.agent_id,"reason":body.reason,"actor":actor.name,"created_at":"2026-12-18T00:00:00Z"}]
    write_json("customers", customers)
    return found

class SupportTicketRequest(BaseModel):
    title: str
    category: str
    description: str
    priority: str = "MEDIUM"

@app.get("/api/v1/support-tickets")
def support_tickets(actor: Actor = Depends(require_actor)):
    items = read_json("support_tickets")
    if actor.role != "SUPER_ADMIN":
        items = [x for x in items if x.get("tenant_id") == actor.tenant_id]
    return {"data":items}

@app.post("/api/v1/support-tickets")
def create_support_ticket(body: SupportTicketRequest, actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT")
    items = read_json("support_tickets")
    item = {"id":"ticket-"+str(uuid.uuid4()),"tenant_id":actor.tenant_id,"title":body.title,"category":body.category,"description":body.description,"priority":body.priority,"status":"OPEN","created_by":actor.name,"messages":[]}
    items.insert(0, item)
    write_json("support_tickets", items)
    return item

class DailyReportRequest(BaseModel):
    report_date: date
    opening_cash: str
    actual_closing_cash: str
    cash_handed_over: str = "0.00"
    remarks: Optional[str] = None

@app.post("/api/v1/daily-reports")
def submit_daily_report(body: DailyReportRequest, actor: Actor = Depends(require_actor)):
    require_roles(actor, "TRAVEL_AGENT", "ADMIN")
    reports = read_json("agent_daily_reports")
    cash_collections = decimal2("0.00")
    for r in read_json("repayments"):
        if r.get("mode") == "CASH" and r.get("payment_date") == body.report_date.isoformat():
            cash_collections += decimal2(r["amount"])
    opening = decimal2(body.opening_cash)
    closing_expected = opening + cash_collections - decimal2(body.cash_handed_over)
    actual = decimal2(body.actual_closing_cash)
    item = {"id":"daily-"+str(uuid.uuid4()),"tenant_id":actor.tenant_id,"agent_id":actor.agent_id or "ta-001","report_date":body.report_date.isoformat(),"opening_cash":f"{opening:.2f}","cash_collections":f"{cash_collections:.2f}","cash_handed_over":f"{decimal2(body.cash_handed_over):.2f}","expected_closing_cash":f"{closing_expected:.2f}","actual_closing_cash":f"{actual:.2f}","cash_variance":f"{actual-closing_expected:.2f}","remarks":body.remarks,"status":"SUBMITTED"}
    reports.insert(0, item)
    write_json("agent_daily_reports", reports)
    return item

@app.get("/api/v1/daily-reports")
def daily_reports(actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "TRAVEL_AGENT", "SUPER_ADMIN")
    items = read_json("agent_daily_reports")
    if actor.role == "TRAVEL_AGENT":
        items = [x for x in items if x.get("tenant_id") == actor.tenant_id and x.get("agent_id") == actor.agent_id]
    elif actor.role == "ADMIN":
        items = [x for x in items if x.get("tenant_id") == actor.tenant_id]
    return {"data":items}

@app.get("/api/v1/travel-agents")
def travel_agents(actor: Actor = Depends(require_actor)):
    require_roles(actor, "ADMIN", "SUPER_ADMIN")
    items = read_json("travel_agents")
    if actor.role == "ADMIN":
        items = [x for x in items if x.get("tenant_id") == actor.tenant_id]
    return {"data":items}

@app.get("/api/v1/reports/summary")
def report_summary(actor: Actor = Depends(require_actor)): 
    if actor.role == "TRAVEL_AGENT":
        data = read_json("agent_daily_reports")
        return {"role":"TRAVEL_AGENT","data":[x for x in data if x.get("agent_id") == actor.agent_id and x.get("tenant_id") == actor.tenant_id]}
    return {"role":actor.role,"dashboard":dashboard()}
