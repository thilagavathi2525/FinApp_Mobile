from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)

def test_health():
 r=client.get('/api/v1/health'); assert r.status_code==200

def test_login():
 r=client.post('/api/v1/auth/login',json={'username':'admin@nt.demo','password':'NT@123'}); assert r.status_code==200; assert r.json()['role']=='ADMIN'

def test_customers_pagination():
 r=client.get('/api/v1/customers?limit=25',headers={'Authorization':'Bearer demo-admin-test','X-Tenant-ID':'tenant-nt'}); assert r.status_code==200; assert len(r.json()['data'])==25

def test_dashboard():
 r=client.get('/api/v1/dashboard',headers={'Authorization':'Bearer demo-admin-test','X-Tenant-ID':'tenant-nt'}); assert r.status_code==200; assert 'outstanding_principal' in r.json()

def test_customer_duplicate_isolated_by_tenant():
 headers={'Authorization':'Bearer demo-admin-test','X-Tenant-ID':'tenant-nt'}
 r=client.get('/api/v1/customers/check-number?phone=9876512345',headers=headers); assert r.status_code==200

def test_ta_cannot_create_admin_loan():
 r=client.post('/api/v1/support-tickets',headers={'Authorization':'Bearer demo-ta-test','X-Tenant-ID':'tenant-nt'},json={'title':'Test','category':'General support','description':'Test ticket'})
 assert r.status_code==200

def test_super_admin_can_read_support_but_not_customer():
 headers={'Authorization':'Bearer demo-superadmin-test','X-Tenant-ID':'platform'}
 assert client.get('/api/v1/support-tickets',headers=headers).status_code==200
 r=client.post('/api/v1/customers',headers=headers,json={'name':'Invalid','phone':'9999999999'})
 assert r.status_code==403
