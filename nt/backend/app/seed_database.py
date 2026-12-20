import json, os, random
from datetime import date, timedelta
from decimal import Decimal

DATA_DIR=os.path.dirname(__file__)
DATA_DIR=os.path.join(DATA_DIR,"data")
os.makedirs(DATA_DIR,exist_ok=True)
random.seed(428197)

names=["Ramesh Kumar","Sathya Priya","Vijay M","Arun K","Priya Natarajan","Karthik Raja","Meena S","Divya Shankar","Suresh Patel","Lakshmi Iyer"]
customers=[]
loans=[]
terms=[]
installments=[]
repayments=[]
allocations=[]
reversals=[]
receipts=[]
credit=[]
reminders=[]
notifications=[]

for i in range(100):
    tenant_id="tenant-nt" if i<70 else ("tenant-two" if i<85 else "tenant-three")
    name=names[i%len(names)] if i<10 else f"{random.choice(names)} {chr(65+i%26)}"
    account="ACTIVE" if i<72 else "INACTIVE"
    contact=["UNKNOWN","REACHABLE","UNREACHABLE"][i%7%3]
    overdue=(0 if i%6==0 else 1 if i%6==1 else 2 if i%6==2 else 3)
    risk="NO_OPEN_LOAN" if account=="INACTIVE" else ("CRITICAL" if overdue>=3 else "HIGH" if overdue==2 else "MODERATE" if overdue==1 else "REGULAR")
    customers.append({"id":f"customer-{i+1:03d}","tenant_id":tenant_id,"code":f"CUS-{1001+i}","name":name,"phone":f"98765{i:05d}"[-10:],"account_status":account,"contact_status":contact,"repayment_risk":risk,"outstanding_principal":f"{(random.randint(20,400)*1000):.2f}" if account=="ACTIVE" else "0.00","overdue_amount":f"{overdue*5000:.2f}","overdue_instalments":overdue})

for i in range(150):
    ci=(i%100)+1
    principal=random.choice([50000,80000,100000,150000,200000])
    outstanding=principal if i%5 else principal//2
    state="OPEN" if i<120 else "CLOSED"
    loans.append({"id":f"loan-{i+1:03d}","customer_id":f"customer-{ci:03d}","code":f"LN-{2026001+i}","state":state,"principal_disbursed":f"{principal:.2f}","outstanding_principal":f"{outstanding:.2f}","version":1,"disbursement_date":"2026-06-15","product":"Interest-free Demo Loan"})
    terms.append({"id":f"term-{i+1:03d}","loan_id":f"loan-{i+1:03d}","principal":f"{principal:.2f}","frequency":"MONTHLY","installment_count":10,"policy_version":"principal-only-v1"})

for i in range(1000):
    loan_index=i%150
    seq=(i//150)+1
    due=date(2026,1,1)+timedelta(days=30*((i//150)+loan_index%6))
    required=random.choice([5000,8000,10000,12000])
    is_paid=i%4==0
    remaining="0.00" if is_paid else f"{required:.2f}" if due<date(2026,12,17) else f"{required:.2f}"
    installments.append({"id":f"installment-{i+1:04d}","loan_id":f"loan-{loan_index+1:03d}","sequence":seq,"due_date":due.isoformat(),"required_amount":f"{required:.2f}","principal_due":f"{required:.2f}","interest_due":"0.00","paid_amount":"0.00" if not is_paid else f"{required:.2f}","remaining_amount":remaining,"status":"PAID" if is_paid else ("OVERDUE" if due<date(2026,12,17) else "UPCOMING")})

for i in range(500):
    loan_index=i%150
    amount=random.choice([5000,8000,10000,15000])
    payment_date=date(2026,7,1)+timedelta(days=(i*3)%170)
    rid=f"repayment-{i+1:04d}" 
    repayments.append({"id":rid,"loan_id":f"loan-{loan_index+1:03d}","customer_id":loans[loan_index]["customer_id"],"payment_date":payment_date.isoformat(),"amount":f"{amount:.2f}","mode":"CASH" if i%3==0 else "UPI","external_reference":f"REF{i:04d}","status":"CONFIRMED","idempotency_key":f"idem-{i+1:04d}"})
    allocations.append({"repayment_id":rid,"installment_id":f"installment-{i+1:04d}","principal_amount":f"{amount:.2f}","interest_amount":"0.00"})

for i in range(20):
    receipts.append({"id":f"receipt-{i+1:03d}","repayment_id":f"repayment-{i+1:04d}","number":f"NT-RCPT-{2026000+i+1}","issued_at":"2026-12-17T10:00:00Z","status":"ISSUED"})

for i in range(100):
    credit.append({"customer_id":f"customer-{i+1:03d}","provider":"DEMO_CIBIL","score":random.choice([612,650,720,780,None]),"status":"DEMO_ONLY","retrieved_at":"2026-12-15","disclaimer":"Fictional demonstration score; not an actual bureau report."})

for i in range(40):
    reminders.append({"id":f"task-{i+1:03d}","customer_id":f"customer-{(i%100)+1:03d}","loan_id":f"loan-{(i%150)+1:03d}","type":"OVERDUE_FOLLOWUP" if i%3==0 else "UPCOMING_PAYMENT","due_at":"2026-12-17","state":"OPEN","dedup_key":f"task-dedup-{i+1}"})

notifications=[{"id":f"notification-{i+1}","title":"Payment reminder","message":"A fictional customer payment is due.","unread":i<5,"created_at":"2026-12-17T08:00:00Z"} for i in range(12)]

files={"users":[{"id":"member-superadmin","username":"superadmin@nt.demo","role":"SUPER_ADMIN","name":"Platform Super Admin","tenant_id":"platform"},{"id":"member-owner","username":"admin@nt.demo","role":"ADMIN","name":"Anitha R","tenant_id":"tenant-nt"},{"id":"member-ta","username":"ta@nt.demo","role":"TRAVEL_AGENT","name":"Manoj T","tenant_id":"tenant-nt","agent_id":"ta-001"}],"organizations":[{"id":"tenant-nt","name":"Sri Lakshmi Finance"}],"branches":[{"id":"branch-main","tenant_id":"tenant-nt","name":"Chennai Main"}],"roles":[{"name":"OWNER"},{"name":"ADMIN"},{"name":"COLLECTION_AGENT"}],"customers":customers,"loan_products":[{"id":"product-1","code":"DEMO-FREE","name":"Interest-free Demo Loan","frequency":"MONTHLY","active":True}],"loans":loans,"loan_terms":terms,"installments":installments,"repayments":repayments,"payment_allocations":allocations,"payment_reversals":reversals,"receipts":receipts,"contact_attempts":[],"credit_bureau_snapshots":credit,"reminders":reminders,"notifications":notifications,"travel_agents":[{"id":"ta-001","tenant_id":"tenant-nt","name":"Manoj T","mobile":"9876500001","area":"North Chennai","daily_target":"50000.00","status":"ACTIVE","rating":4.2},{"id":"ta-002","tenant_id":"tenant-nt","name":"Priya S","mobile":"9876500002","area":"South Chennai","daily_target":"45000.00","status":"ACTIVE","rating":4.0}],"support_tickets":[],"agent_daily_reports":[],"employees":[{"id":"employee-1","name":"Nagendran G","role":"OWNER","status":"ACTIVE"},{"id":"employee-2","name":"Anitha R","role":"ADMIN","status":"ACTIVE"},{"id":"employee-3","name":"Manoj T","role":"COLLECTION_AGENT","status":"ACTIVE"}],"income":[],"expenses":[],"settings":{"theme":"light","locale":"en","business_name":"Sri Lakshmi Finance","branch":"Chennai Main"},"audit_logs":[],"journal_entries":[]}

for name,data in files.items():
    with open(os.path.join(DATA_DIR,name+".json"),"w",encoding="utf-8") as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
print("Seeded 100 customers, 150 loans, 1000 installments, 500 repayments")

if __name__=="__main__":
    pass
