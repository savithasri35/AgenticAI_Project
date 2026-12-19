def test_register_and_login(client):
    # register
    res = client.post('/api/register', json={
        'full_name': 'Jane Doe',
        'email': 'jane@example.com',
        'password': 'secret123',
        'college_name': 'ABC College',
        'department': 'CSE',
        'graduation_year': 2026,
        'career_interests': 'AI'
    })
    assert res.status_code == 201
    data = res.get_json()
    assert 'access_token' in data
    assert data['user']['email'] == 'jane@example.com'

    # login
    res2 = client.post('/api/login', json={'email': 'jane@example.com', 'password': 'secret123'})
    assert res2.status_code == 200
    data2 = res2.get_json()
    assert 'access_token' in data2


def test_login_invalid_password(client):
    client.post('/api/register', json={
        'full_name': 'Jane Doe',
        'email': 'jane2@example.com',
        'password': 'secret123',
    })
    res = client.post('/api/login', json={'email': 'jane2@example.com', 'password': 'wrong'})
    assert res.status_code == 401


def test_protected_profile_requires_auth(client):
    res = client.get('/api/profile')
    assert res.status_code in (401, 422)


def test_profile_with_auth(client):
    reg = client.post('/api/register', json={
        'full_name': 'Jane Doe',
        'email': 'jane3@example.com',
        'password': 'secret123',
    })
    token = reg.get_json()['access_token']
    res = client.get('/api/profile', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    data = res.get_json()
    assert data['email'] == 'jane3@example.com'
    assert data['full_name'] == 'Jane Doe'
