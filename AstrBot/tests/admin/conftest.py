"""
Pytest configuration for admin tests.
"""

import pytest
import tempfile
import os
from app import create_app
from app.extensions import db as _db


@pytest.fixture(scope='function')
def app():
    """
    Create and configure a test Flask application instance.
    """
    # Set environment variables before creating app
    os.environ['JWT_ACCESS_TOKEN_EXPIRES'] = '900'
    os.environ['JWT_REFRESH_TOKEN_EXPIRES'] = '604800'
    os.environ['JWT_SECRET_KEY'] = 'test-secret-key'
    os.environ['REDIS_URL'] = 'redis://localhost:6379/15'  # Set Redis URL before app creation
    
    # Create a temporary database file
    db_fd, db_path = tempfile.mkstemp()
    
    # Create app with test config
    app = create_app()
    
    from datetime import timedelta
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SECRET_KEY': 'test-secret-key',
        'REDIS_URL': 'redis://localhost:6379/15',  # Use test database
    })
    
    # Create database tables
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()
    
    # Close and remove the temporary database
    os.close(db_fd)
    os.unlink(db_path)
    
    # Clean up environment variables
    os.environ.pop('JWT_ACCESS_TOKEN_EXPIRES', None)
    os.environ.pop('JWT_REFRESH_TOKEN_EXPIRES', None)
    os.environ.pop('JWT_SECRET_KEY', None)
    os.environ.pop('REDIS_URL', None)
    os.environ.pop('JWT_SECRET_KEY', None)


@pytest.fixture(scope='function')
def client(app):
    """
    Create a test client for the app.
    """
    return app.test_client()


@pytest.fixture(scope='function')
def db(app):
    """
    Provide the database instance.
    """
    with app.app_context():
        yield _db


@pytest.fixture(scope='function')
def db_session(app, db):
    """
    Provide a database session for tests.
    """
    with app.app_context():
        connection = db.engine.connect()
        transaction = connection.begin()
        
        # Bind the session to the connection
        session = db.create_scoped_session(
            options={'bind': connection, 'binds': {}}
        )
        db.session = session
        
        yield session
        
        # Rollback and cleanup
        session.close()
        transaction.rollback()
        connection.close()
