import os
from celery import Celery
from app import create_app

flask_app = create_app()

def make_celery(app):
    celery = Celery(
        __name__,
        broker=os.getenv("REDIS_URL", "redis://redis:6379/0"),
        backend=os.getenv("REDIS_URL", "redis://redis:6379/0"),
    )
    celery.conf.update(app.config)
    TaskBase = celery.Task
    class ContextTask(TaskBase):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return TaskBase.__call__(self, *args, **kwargs)
    celery.Task = ContextTask
    return celery

celery = make_celery(flask_app)










