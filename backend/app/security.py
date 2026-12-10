import base64, hashlib, hmac, json, os, time
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from .models import User
oauth2=OAuth2PasswordBearer(tokenUrl='/api/auth/login')
def _b64(data:bytes)->str: return base64.urlsafe_b64encode(data).rstrip(b'=').decode()
def hash_password(password:str)->str:
    salt=os.urandom(16); digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,240000)
    return 'pbkdf2_sha256$240000$'+_b64(salt)+'$'+_b64(digest)
def verify_password(password:str,encoded:str)->bool:
    try:
        scheme,iterations,salt,digest=encoded.split('$'); actual=hashlib.pbkdf2_hmac('sha256',password.encode(),base64.urlsafe_b64decode(salt+'==='),int(iterations))
        return scheme=='pbkdf2_sha256' and hmac.compare_digest(_b64(actual),digest)
    except Exception: return False
def create_token(user):
    header=_b64(json.dumps({'alg':'HS256','typ':'JWT'},separators=(',',':')).encode())
    payload=_b64(json.dumps({'sub':str(user.id),'exp':int(time.time())+43200},separators=(',',':')).encode())
    signature=_b64(hmac.new(settings.secret_key.encode(),f'{header}.{payload}'.encode(),hashlib.sha256).digest())
    return f'{header}.{payload}.{signature}'
def current_user(token:str=Depends(oauth2),db:Session=Depends(get_db)):
    try:
        header,payload,signature=token.split('.')
        expected=_b64(hmac.new(settings.secret_key.encode(),f'{header}.{payload}'.encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(signature,expected): raise ValueError('signature')
        data=json.loads(base64.urlsafe_b64decode(payload+'==='))
        if int(data.get('exp',0))<int(time.time()): raise ValueError('expired')
        uid=data.get('sub')
    except Exception: raise HTTPException(401,'Invalid or expired session')
    user=db.get(User,int(uid)) if uid else None
    if not user or not user.is_active: raise HTTPException(401,'Account unavailable')
    return user
