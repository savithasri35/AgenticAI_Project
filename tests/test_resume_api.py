import io


def _register(client, email='resume@example.com'):
    res = client.post('/api/register', json={
        'full_name': 'Resume User',
        'email': email,
        'password': 'secret123',
    })
    return res.get_json()['access_token']


def test_resume_upload_rejects_bad_extension(client):
    token = _register(client, 'badext@example.com')
    data = {
        'file': (io.BytesIO(b'hello'), 'resume.txt')
    }
    res = client.post('/api/resume/upload', data=data, headers={'Authorization': f'Bearer {token}'}, content_type='multipart/form-data')
    assert res.status_code == 400
    assert 'PDF and DOCX' in res.get_json()['error']


def test_resume_upload_and_analysis_docx(client):
    # create a minimal docx in memory
    from docx import Document
    doc = Document()
    doc.add_heading('John Doe', 0)
    doc.add_paragraph('Skills')
    doc.add_paragraph('Python, Flask, SQL, Git, Communication')
    doc.add_paragraph('Education')
    doc.add_paragraph('B.Tech in Computer Science, ABC University, 2026')
    doc.add_paragraph('Projects')
    doc.add_paragraph('Built a REST API application using Flask and SQL')
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    token = _register(client, 'docx@example.com')
    data = {'file': (buf, 'resume.docx')}
    res = client.post('/api/resume/upload', data=data, headers={'Authorization': f'Bearer {token}'}, content_type='multipart/form-data')
    assert res.status_code == 201
    payload = res.get_json()
    resume = payload['resume']
    names = {s['name'] for s in resume['skills']}
    assert 'Python' in names
    assert 'Flask' in names
    assert 'SQL' in names
    assert 'Git' in names
    assert len(resume['education']) >= 1

    # analysis endpoint should return same resume
    res2 = client.get('/api/resume/analysis', headers={'Authorization': f'Bearer {token}'})
    assert res2.status_code == 200
    assert res2.get_json()['resume']['filename'] == 'resume.docx'
