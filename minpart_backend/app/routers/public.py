from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas

router = APIRouter(tags=["Public"])

@router.get("/equipment", response_model=List[schemas.EquipmentOut])
def get_equipment_public(
    category: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Получить список оборудования (публичный endpoint)"""
    query = db.query(models.Equipment)
    
    if category:
        query = query.filter(models.Equipment.category == category)
    
    equipment = query.order_by(models.Equipment.id).offset(skip).limit(limit).all()
    return equipment

@router.get("/services", response_model=List[schemas.ServiceOut])
def get_services_public(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Получить список услуг (публичный endpoint)"""
    services = db.query(models.Service).order_by(models.Service.id).offset(skip).limit(limit).all()
    return services