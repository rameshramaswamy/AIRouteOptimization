from celery import Celery
from src.config import settings

def get_celery_app():
    app = Celery("optimizer", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
    # Update producer settings
    app.conf.update(
        task_serializer="msgpack",
        result_serializer="msgpack",
        accept_content=["msgpack", "json"]
    )
    return app