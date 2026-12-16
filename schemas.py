from pydantic import BaseModel, HttpUrl, Field, field_validator, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime

class UrlCreate(BaseModel):
    original_url :  HttpUrl
    expires_at: Optional[datetime] = None
    
    @field_validator("expires_at", mode="before")
    @classmethod
    def validate_expires_at(cls, value):
        if value is None:
            return value
        
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%d-%m-%Y %I:%M %p",
            "%d/%m/%Y %H:%M",
            "%Y/%m/%d %H:%M"
        ]
        
        parsed_date = None
        
        for date_format in formats:
            try:
                parsed_date = datetime.strptime(value, date_format)
                break
            except ValueError:
                continue
            
        if parsed_date is None:
            raise ValueError("Please use one of the following formats: YYYY-MM-DD HH:MM:SS, DD-MM-YYYY HH:MM AM/PM, DD/MM/YYYY HH:MM, or YYYY/MM/DD HH:MM")
        
        if parsed_date <= datetime.now():
            raise ValueError("Expiration date must be in the future")
        
        return parsed_date
    
    
class UrlResponse(BaseModel):
    original_url : HttpUrl
    short_code: str
    short_url : HttpUrl
    clicks : int
    expires_at : Optional[datetime] = None
    
class UrlAnalytics(BaseModel):
    short_code :str
    original_url : HttpUrl
    clicks : int
    
class UserRegister(BaseModel):
    name : str = Field(min_length=1, max_length=100)
    email : EmailStr
    password : str = Field(min_length=8, max_length=100)
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        
        return value
    
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return str(value).strip().lower()
    
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    is_active: int
    created_at: datetime
    
class Token(BaseModel):
    access_token: str
    token_type: str
    