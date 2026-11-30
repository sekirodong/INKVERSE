import pytest
from flask import Flask
from app.extensions import db as _db


@pytest.fixture(scope='session')
def base_app():
    """Create a minimal application for the tests."""
    _app = Flask(__name__)
    _app.config['TESTING'] = True
    _app.config['SECRET_KEY'] = 'test-secret-key-for-sessions'
    _app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    _app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    _db.init_app(_app)
    
    # Register blueprints for API testing
    from app.routes.metaphysics import metaphysics_bp
    from app.routes.fortune import fortune_bp
    _app.register_blueprint(metaphysics_bp)
    _app.register_blueprint(fortune_bp)
    
    # Import models to register them with SQLAlchemy
    with _app.app_context():
        from app.models import Conversation, Message, User, InkCoin, InkCoinTransaction, FortuneRecord, MBTIResult
    
    ctx = _app.app_context()
    ctx.push()
    
    yield _app
    
    ctx.pop()


@pytest.fixture(scope='function')
def base_db(base_app):
    """Create a clean database for each test."""
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


@pytest.fixture(scope='function')
def session(base_db):
    """Create a database session for tests."""
    return base_db.session
