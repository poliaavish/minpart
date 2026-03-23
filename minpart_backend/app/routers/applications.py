from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.core.email_handler import send_new_application_email

router = APIRouter(tags=["Applications"])

@router.post("/applications", response_model=schemas.ApplicationOut)
def create_application(
    application: schemas.ApplicationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Создание новой заявки от пользователя"""
    # Используем model_dump() для Pydantic v2 (вместо устаревшего dict())
    application_data = application.model_dump()
    db_application = models.Application(**application_data)
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    
    # Отправка email в фоновом режиме
    background_tasks.add_task(send_new_application_email, {
        'id': db_application.id,
        'customer_name': db_application.customer_name,
        'email': db_application.email,
        'phone': db_application.phone,
        'company': db_application.company,
        'message': db_application.message,
        'created_at': db_application.created_at
    })
    
    return db_application