from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# Для заявок
class ApplicationCreate(BaseModel):
    customer_name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None  # Название компании (необязательное)
    message: str

class ApplicationOut(ApplicationCreate):
    id: int
    status: str
    created_at: datetime
    admin_notes: Optional[str] = None
    
    class Config:
        from_attributes = True

# Для админ-панели
class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    admin_notes: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class AdminLogin(BaseModel):
    username: str
    password: str

# Для оборудования
class EquipmentBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    specifications: Optional[str] = None
    image_url: Optional[str] = None

class EquipmentOut(EquipmentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class EquipmentSpecificationsUpdate(BaseModel):
    specifications: str  # Только характеристики можно изменять (без категории и описания)

# Для услуг
class ServiceBase(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None

class ServiceOut(ServiceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None