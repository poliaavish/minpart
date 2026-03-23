from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, datetime, timezone
from typing import List
from app.database import get_db
from app import models, schemas
from app.core.security import authenticate_admin, create_access_token
from app.core.config import settings

router = APIRouter(tags=["Admin"], prefix="/admin")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/admin/token")

def get_current_admin(token: str = Depends(oauth2_scheme)):
    """Зависимость для проверки JWT токена администратора"""
    from jose import JWTError, jwt
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверные учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None or username != settings.ADMIN_USERNAME:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return username

@router.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Авторизация администратора (единственный аккаунт)"""
    if not authenticate_admin(form_data.username, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль",
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/applications", response_model=List[schemas.ApplicationOut])
def get_applications(
    status_filter: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить список заявок (только для администратора)"""
    query = db.query(models.Application)
    
    if status_filter:
        query = query.filter(models.Application.status == status_filter)
    
    return query.order_by(models.Application.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/applications/{application_id}", response_model=schemas.ApplicationOut)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить детали заявки по ID (только для администратора)"""
    db_application = db.query(models.Application).filter(models.Application.id == application_id).first()
    
    if not db_application:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    return db_application

@router.patch("/applications/{application_id}", response_model=schemas.ApplicationOut)
def update_application(
    application_id: int,
    application_update: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Обновить статус заявки или добавить заметки (только для администратора)"""
    db_application = db.query(models.Application).filter(models.Application.id == application_id).first()
    
    if not db_application:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    update_data = application_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_application, field, value)
    
    db.commit()
    db.refresh(db_application)
    return db_application

@router.delete("/applications/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Удалить заявку (только для администратора, только если статус 'закрытая')"""
    db_application = db.query(models.Application).filter(models.Application.id == application_id).first()
    
    if not db_application:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    # Проверка статуса - можно удалять только закрытые заявки
    if db_application.status != "закрытая":
        raise HTTPException(
            status_code=400,
            detail="Можно удалять только заявки со статусом 'закрытая'"
        )
    
    db.delete(db_application)
    db.commit()
    
    return {"message": "Заявка успешно удалена", "id": application_id}

@router.get("/dashboard/stats")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Статистика для админ-панели"""
    total = db.query(models.Application).count()
    new = db.query(models.Application).filter(models.Application.status == "новая").count()
    viewed = db.query(models.Application).filter(models.Application.status == "просмотренная").count()
    closed = db.query(models.Application).filter(models.Application.status == "закрытая").count()
    
    return {
        "total_applications": total,
        "new_applications": new,
        "viewed_applications": viewed,
        "closed_applications": closed
    }

# Endpoints для работы с оборудованием
@router.get("/equipment", response_model=List[schemas.EquipmentOut])
def get_equipment(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить список всего оборудования (только для администратора)"""
    equipment = db.query(models.Equipment).order_by(models.Equipment.id).offset(skip).limit(limit).all()
    return equipment

@router.get("/equipment/{equipment_id}", response_model=schemas.EquipmentOut)
def get_equipment_item(
    equipment_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить оборудование по ID (только для администратора)"""
    db_equipment = db.query(models.Equipment).filter(models.Equipment.id == equipment_id).first()
    
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    
    return db_equipment

@router.patch("/equipment/{equipment_id}/specifications", response_model=schemas.EquipmentOut)
def update_equipment_specifications(
    equipment_id: int,
    specifications_update: schemas.EquipmentSpecificationsUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Обновить только характеристики оборудования (только для администратора)"""
    db_equipment = db.query(models.Equipment).filter(models.Equipment.id == equipment_id).first()
    
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    
    # Обновляем только поле specifications (без категории и описания)
    db_equipment.specifications = specifications_update.specifications
    db_equipment.updated_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(db_equipment)
    return db_equipment

# Endpoints для работы с услугами
@router.get("/services", response_model=List[schemas.ServiceOut])
def get_services(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить список всех услуг (только для администратора)"""
    services = db.query(models.Service).order_by(models.Service.id).offset(skip).limit(limit).all()
    return services

@router.get("/services/{service_id}", response_model=schemas.ServiceOut)
def get_service(
    service_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Получить услугу по ID (только для администратора)"""
    db_service = db.query(models.Service).filter(models.Service.id == service_id).first()
    
    if not db_service:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    
    return db_service

@router.patch("/services/{service_id}", response_model=schemas.ServiceOut)
def update_service(
    service_id: int,
    service_update: schemas.ServiceUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin)
):
    """Обновить услугу (только для администратора)"""
    db_service = db.query(models.Service).filter(models.Service.id == service_id).first()
    
    if not db_service:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    
    update_data = service_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_service, field, value)
    
    db_service.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_service)
    return db_service