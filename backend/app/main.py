from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from datetime import date
from io import StringIO
import csv
from .database import Base, engine, get_db
from .models import User, VASP
from .schemas import LoginIn, VASPIn, VASPOut, UserOut
from .security import verify_password, create_token, current_user
from .config import settings
Base.metadata.create_all(bind=engine)
app=FastAPI(title=settings.app_name,version='1.0.0',description='VASP directory and transparent demonstration risk scoring API')
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in settings.cors_origins.split(',')],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
def assess(v):
    score=10
    status=(v.registration_status or 'Unknown').lower()
    score += {'registered':0,'pending':12,'unregistered':32,'unknown':20}.get(status,18)
    if v.sanctions_exposure: score+=35
    if v.adverse_media: score+=15
    score += round((100-int(v.transparency_score))/5)
    score=max(0,min(100,score))
    return score, ('High' if score>=65 else 'Medium' if score>=35 else 'Low')
def recalc(v):
    v.risk_score,v.risk_level=assess(v)
    return v
@app.get('/api/health')
def health(): return {'status':'ok','database':'connected'}
@app.post('/api/auth/login')
def login(payload:LoginIn,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==payload.email.lower()))
    if not user or not user.is_active or not verify_password(payload.password,user.password_hash): raise HTTPException(401,'Invalid email or password')
    return {'access_token':create_token(user),'token_type':'bearer','user':{'id':user.id,'email':user.email,'role':user.role}}
@app.get('/api/auth/me',response_model=UserOut)
def me(user:User=Depends(current_user)): return user
@app.get('/api/dashboard')
def dashboard(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=list(db.scalars(select(VASP)).all())
    return {'total_vasps':len(rows),'high_risk':sum(x.risk_level=='High' for x in rows),'medium_risk':sum(x.risk_level=='Medium' for x in rows),'low_risk':sum(x.risk_level=='Low' for x in rows),'sanctions_flags':sum(x.sanctions_exposure for x in rows),'unregistered':sum(x.registration_status=='Unregistered' for x in rows),'countries':len(set(x.country for x in rows)),'recent': [VASPOut.model_validate(x).model_dump() for x in sorted(rows,key=lambda z:z.updated_at or z.created_at,reverse=True)[:5]]}
@app.get('/api/vasps',response_model=list[VASPOut])
def list_vasps(q:str|None=None,risk:str|None=None,country:str|None=None,status:str|None=None,service:str|None=None,db:Session=Depends(get_db),user:User=Depends(current_user)):
    stmt=select(VASP)
    if q: stmt=stmt.where(or_(VASP.name.ilike(f'%{q}%'),VASP.legal_name.ilike(f'%{q}%'),VASP.country.ilike(f'%{q}%'),VASP.regulator.ilike(f'%{q}%')))
    if risk and risk!='All': stmt=stmt.where(VASP.risk_level==risk)
    if country and country!='All': stmt=stmt.where(VASP.country==country)
    if status and status!='All': stmt=stmt.where(VASP.registration_status==status)
    if service and service!='All': stmt=stmt.where(VASP.service_type==service)
    return list(db.scalars(stmt.order_by(VASP.name)).all())
@app.post('/api/vasps',response_model=VASPOut)
def create_vasp(payload:VASPIn,db:Session=Depends(get_db),user:User=Depends(current_user)):
    if db.scalar(select(VASP).where(func.lower(VASP.name)==payload.name.lower())): raise HTTPException(409,'A VASP with this name already exists')
    row=recalc(VASP(**payload.model_dump())); db.add(row); db.commit(); db.refresh(row); return row
@app.get('/api/vasps/{vid}',response_model=VASPOut)
def get_vasp(vid:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    row=db.get(VASP,vid)
    if not row: raise HTTPException(404,'VASP not found')
    return row
@app.put('/api/vasps/{vid}',response_model=VASPOut)
def update_vasp(vid:int,payload:VASPIn,db:Session=Depends(get_db),user:User=Depends(current_user)):
    row=db.get(VASP,vid)
    if not row: raise HTTPException(404,'VASP not found')
    duplicate=db.scalar(select(VASP).where(VASP.id!=vid,func.lower(VASP.name)==payload.name.lower()))
    if duplicate: raise HTTPException(409,'A VASP with this name already exists')
    for k,v in payload.model_dump().items(): setattr(row,k,v)
    recalc(row); db.commit(); db.refresh(row); return row
@app.delete('/api/vasps/{vid}')
def delete_vasp(vid:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    row=db.get(VASP,vid)
    if not row: raise HTTPException(404,'VASP not found')
    db.delete(row); db.commit(); return {'message':'VASP record deleted'}
@app.get('/api/meta')
def meta(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=list(db.scalars(select(VASP)).all())
    return {'countries':sorted(set(x.country for x in rows if x.country)),'statuses':sorted(set(x.registration_status for x in rows if x.registration_status)),'services':sorted(set(x.service_type for x in rows if x.service_type))}
@app.get('/api/export.csv')
def export_csv(db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=list(db.scalars(select(VASP).order_by(VASP.name)).all()); out=StringIO(); fields=['id','name','legal_name','country','jurisdiction','website','service_type','registration_status','regulator','license_number','risk_level','risk_score','sanctions_exposure','adverse_media','transparency_score','notes','source_notes','last_reviewed']
    w=csv.DictWriter(out,fieldnames=fields); w.writeheader()
    for x in rows: w.writerow({k:getattr(x,k) for k in fields})
    out.seek(0); return StreamingResponse(iter([out.getvalue()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=blockintel-vasp-directory.csv'})
@app.get('/')
def root(): return {'app':'BLOCKINTEL VASP Finder','docs':'/docs','health':'/api/health'}
