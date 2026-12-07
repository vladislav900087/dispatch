from celery import Celery
from app.settings import settings


celery_app = Celery('dispatch', broker=settings.redis_url, include=['app.tasks'])

