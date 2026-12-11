from sqlalchemy import select
from .database import SessionLocal, Base, engine
from .models import User, VASP
from .security import hash_password
from .config import settings
from datetime import date
SAMPLES=[
 dict(name='Northstar Digital Markets',legal_name='Northstar Digital Markets Ltd.',country='United Kingdom',jurisdiction='United Kingdom',website='https://example.com',service_type='Exchange',registration_status='Registered',regulator='Financial Conduct Authority',license_number='DEMO-FRN-001',transparency_score=88,notes='Demonstration record. Replace with verified registry evidence.',source_notes='Illustrative seed data only.'),
 dict(name='Meridian Crypto Services',legal_name='Meridian Crypto Services Pte. Ltd.',country='Singapore',jurisdiction='Singapore',website='https://example.org',service_type='Custody',registration_status='Pending',regulator='Monetary Authority of Singapore',transparency_score=55,adverse_media=True,notes='Pending status and adverse-media flag are illustrative.',source_notes='Illustrative seed data only.'),
 dict(name='Atlas Peer Exchange',legal_name='Atlas Peer Exchange Inc.',country='United States',jurisdiction='United States',website='https://example.net',service_type='Exchange',registration_status='Unregistered',regulator='Not verified',transparency_score=22,sanctions_exposure=True,adverse_media=True,notes='Elevated flags are deliberately seeded for testing.',source_notes='Illustrative seed data only.'),
 dict(name='Blue Harbor Transfers',legal_name='Blue Harbor Transfers GmbH',country='Germany',jurisdiction='Germany',website='https://example.de',service_type='Transfer',registration_status='Registered',regulator='BaFin',license_number='DEMO-BH-04',transparency_score=74,notes='Demonstration record. Verify against official sources.',source_notes='Illustrative seed data only.'),
 dict(name='Cedar Wallet Network',legal_name='Cedar Wallet Network LLC',country='United Arab Emirates',jurisdiction='UAE',website='https://example.ae',service_type='Wallet',registration_status='Unknown',regulator='',transparency_score=40,notes='No regulatory status supplied in this demo record.',source_notes='Illustrative seed data only.')]
def seed():
 if settings.environment.lower() == 'production':
  raise RuntimeError('The demo seed is disabled in production. Use app.bootstrap_admin to create a real admin account.')
 Base.metadata.create_all(bind=engine); db=SessionLocal()
 try:
  if not db.scalar(select(User).where(User.email=='admin@blockintel.demo')): db.add(User(email='admin@blockintel.demo',password_hash=hash_password('Blockintel@123'),role='admin'))
  if not db.scalar(select(VASP).limit(1)):
   for x in SAMPLES:
    x['last_reviewed']=date.today().isoformat()
    score=10+{'Registered':0,'Pending':12,'Unregistered':32,'Unknown':20}.get(x.get('registration_status','Unknown'),18)
    score+=35 if x.get('sanctions_exposure') else 0
    score+=15 if x.get('adverse_media') else 0
    score+=round((100-int(x.get('transparency_score',50)))/5)
    x['risk_score']=max(0,min(100,score)); x['risk_level']='High' if x['risk_score']>=65 else 'Medium' if x['risk_score']>=35 else 'Low'
    db.add(VASP(**x))
  db.commit()
 finally: db.close()
if __name__=='__main__': seed()
