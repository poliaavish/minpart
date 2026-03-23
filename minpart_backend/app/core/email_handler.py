import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
from datetime import datetime
from html import escape
from app.core.config import settings

def send_new_application_email(application_data: dict):
    """Отправка уведомления администратору о новой заявке"""
    if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.NOTIFICATION_EMAIL]):
        print("⚠️  Email не настроен. Уведомление не отправлено.")
        return  # Email не настроен, просто пропускаем
    
    # Форматирование даты
    created_at = application_data.get('created_at')
    if isinstance(created_at, datetime):
        formatted_date = created_at.strftime("%d.%m.%Y %H:%M:%S")
    else:
        formatted_date = str(created_at) if created_at else "Не указано"
    
    # Безопасное экранирование HTML
    customer_name = escape(str(application_data.get('customer_name', 'Не указано')))
    email = escape(str(application_data.get('email', 'Не указано')))
    phone = escape(str(application_data.get('phone', 'Не указано')))
    company = application_data.get('company')
    company_escaped = escape(str(company)) if company else None
    message = escape(str(application_data.get('message', 'Не указано')))
    
    msg = MIMEMultipart()
    # Правильная кодировка заголовков для кириллицы
    # Используем formataddr для правильного формата адреса
    msg['From'] = formataddr((str(Header("Сайт ООО «МИНПАРТ»", 'utf-8')), settings.SMTP_USER))
    msg['To'] = settings.NOTIFICATION_EMAIL
    msg['Subject'] = Header(f"✅ Новая заявка от {customer_name}", 'utf-8')
    
    body = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f7fa; line-height: 1.6;">
        <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f5f7fa; padding: 20px;">
            <tr>
                <td align="center" style="padding: 20px 0;">
                    <table role="presentation" style="max-width: 600px; width: 100%; background-color: #ffffff; border-radius: 12px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); overflow: hidden;">
                        <!-- Header -->
                        <tr>
                            <td style="background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%); padding: 30px 40px; text-align: center;">
                                <h1 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 700; letter-spacing: 0.5px;">
                                    Новая заявка с сайта
                                </h1>
                                <p style="margin: 8px 0 0 0; color: rgba(255, 255, 255, 0.9); font-size: 14px;">
                                    ООО «МИНПАРТ»
                                </p>
                            </td>
                        </tr>
                        
                        <!-- Content -->
                        <tr>
                            <td style="padding: 40px;">
                                <!-- Customer Info Card -->
                                <div style="background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%); border-radius: 10px; padding: 25px; margin-bottom: 25px; border-left: 4px solid #3b82f6;">
                                    <div style="display: flex; align-items: center; margin-bottom: 20px;">
                                        <div style="width: 48px; height: 48px; background: linear-gradient(135deg, #3b82f6 0%, #1e3a8a 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-right: 15px; flex-shrink: 0;">
                                            <span style="color: #ffffff; font-size: 24px;">👤</span>
                                        </div>
                                        <div>
                                            <p style="margin: 0; color: #64748b; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Клиент</p>
                                            <p style="margin: 4px 0 0 0; color: #1e293b; font-size: 18px; font-weight: 700;">{customer_name}</p>
                                            {f'<p style="margin: 4px 0 0 0; color: #64748b; font-size: 14px;">{company_escaped}</p>' if company_escaped else ''}
                                        </div>
                                    </div>
                                </div>
                                
                                <!-- Contact Info -->
                                <div style="margin-bottom: 25px;">
                                    <div style="display: flex; align-items: center; margin-bottom: 15px; padding: 12px; background-color: #f8fafc; border-radius: 8px;">
                                        <div style="width: 40px; height: 40px; background-color: #dbeafe; border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-right: 15px; flex-shrink: 0;">
                                            <span style="font-size: 20px;">📧</span>
                                        </div>
                                        <div style="flex: 1;">
                                            <p style="margin: 0; color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Email</p>
                                            <p style="margin: 4px 0 0 0; color: #1e293b; font-size: 15px; font-weight: 600;">
                                                <a href="mailto:{email}" style="color: #3b82f6; text-decoration: none;">{email}</a>
                                            </p>
                                        </div>
                                    </div>
                                    
                                    <div style="display: flex; align-items: center; padding: 12px; background-color: #f8fafc; border-radius: 8px;">
                                        <div style="width: 40px; height: 40px; background-color: #dbeafe; border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-right: 15px; flex-shrink: 0;">
                                            <span style="font-size: 20px;">📞</span>
                                        </div>
                                        <div style="flex: 1;">
                                            <p style="margin: 0; color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Телефон</p>
                                            <p style="margin: 4px 0 0 0; color: #1e293b; font-size: 15px; font-weight: 600;">
                                                <a href="tel:{phone}" style="color: #3b82f6; text-decoration: none;">{phone}</a>
                                            </p>
                                        </div>
                                    </div>
                                </div>
                                
                                <!-- Message -->
                                <div style="background-color: #f8fafc; border-radius: 10px; padding: 20px; margin-bottom: 25px; border: 1px solid #e2e8f0;">
                                    <p style="margin: 0 0 12px 0; color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Сообщение</p>
                                    <div style="background-color: #ffffff; padding: 16px; border-radius: 8px; border-left: 3px solid #3b82f6; white-space: pre-wrap; color: #1e293b; font-size: 14px; line-height: 1.7;">
                                        {message}
                                    </div>
                                </div>
                                
                                <!-- Time -->
                                <div style="text-align: center; padding: 15px; background-color: #f8fafc; border-radius: 8px; margin-bottom: 25px;">
                                    <p style="margin: 0; color: #64748b; font-size: 12px; font-weight: 600;">
                                        🕐 Получено: <span style="color: #1e293b;">{formatted_date}</span>
                                    </p>
                                </div>
                            </td>
                        </tr>
                        
                        <!-- Footer -->
                        <tr>
                            <td style="background-color: #f8fafc; padding: 20px 40px; text-align: center; border-top: 1px solid #e2e8f0;">
                                <p style="margin: 0; color: #94a3b8; font-size: 12px; line-height: 1.5;">
                                    Это автоматическое уведомление с сайта ООО «МИНПАРТ»<br>
                                    Пожалуйста, не отвечайте на это письмо
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    
    msg.attach(MIMEText(body, 'html'))
    
    # Отправка email
    if settings.SMTP_USE_SSL:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=context) as server:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    else:
        # Альтернатива: порт 587 с STARTTLS
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    
    print(f"✅ Уведомление о заявке #{application_data['id']} отправлено на {settings.NOTIFICATION_EMAIL}")