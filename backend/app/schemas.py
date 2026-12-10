from pydantic import BaseModel, EmailStr, Field, ConfigDict
class LoginIn(BaseModel): email: EmailStr; password: str
class VASPIn(BaseModel):
    name: str = Field(min_length=2,max_length=180); legal_name: str=''; country: str; jurisdiction: str=''; website: str=''; service_type: str='Exchange'; registration_status: str='Unknown'; regulator: str=''; license_number: str=''; sanctions_exposure: bool=False; adverse_media: bool=False; transparency_score: int=Field(default=50,ge=0,le=100); notes: str=''; source_notes: str=''; last_reviewed: str=''
class VASPOut(VASPIn):
    model_config=ConfigDict(from_attributes=True)
    id: int; risk_level: str; risk_score: int
class UserOut(BaseModel): id:int; email:str; role:str
