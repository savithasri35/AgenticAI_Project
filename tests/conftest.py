import os
import sys
import tempfile
import pytest

# Ensure backend package is importable when running tests from project root
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BACKEND = os.path.join(ROOT, 'backend')
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

# Setup test app with temp db
os.environ['DATABASE_URL'] = 'sqlite:///' + os.path.join(tempfile.gettempdir(), 'skillbridge_test.db').replace('\\', '/')
os.environ['JWT_SECRET_KEY'] = 'test-jwt'
os.environ['SECRET_KEY'] = 'test-secret'

from app import create_app
from app.models import db


@pytest.fixture()
def app():
    app = create_app()
    app.config.update(TESTING=True)
    yield app
    with app.app_context():
        db.session.remove()


@pytest.fixture()
def client(app):
    return app.test_client()


def register_and_login(client, email='test@example.com'):
    payload = {
        'full_name': 'Test Student',
        'email': email,
        'password': 'password123',
        'college_name': 'Test College',
        'department': 'CSE',
        'graduation_year': 2026,
        'career_interests': 'Web Development'
    }
    r = client.post('/api/register', json=payload)
    assert r.status_code == 201
    data = r.get_json()
    return data['access_token']
