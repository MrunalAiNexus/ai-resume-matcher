import io
from docx import Document


def make_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


def test_upload_rejects_bad_filetype(client, auth_headers):
    r = client.post(
        "/api/resumes/upload",
        headers=auth_headers,
        files={"file": ("resume.txt", b"hello world", "text/plain")},
    )
    assert r.status_code == 400


def test_upload_rejects_empty_file(client, auth_headers):
    r = client.post(
        "/api/resumes/upload",
        headers=auth_headers,
        files={"file": ("resume.docx", b"", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert r.status_code == 400


def test_upload_valid_docx_succeeds(client, auth_headers):
    content = make_docx_bytes("Jane Smith\njane@example.com\n\nSKILLS\nPython, SQL, Docker\n\nEDUCATION\nB.Sc Computer Science, 2023")
    r = client.post(
        "/api/resumes/upload",
        headers=auth_headers,
        files={"file": ("resume.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["parsed_data"]["personal_info"]["email"] == "jane@example.com"
    assert "python" in data["parsed_data"]["skills"].get("Programming Languages", [])


def test_full_analysis_flow(client, auth_headers):
    content = make_docx_bytes("Jane Smith\njane@example.com\n\nSKILLS\nPython, FastAPI, PostgreSQL, Docker\n\nEDUCATION\nB.Sc Computer Science, 2023")
    r = client.post(
        "/api/resumes/upload",
        headers=auth_headers,
        files={"file": ("resume.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    resume_id = r.json()["id"]

    r2 = client.post(
        "/api/jobs",
        headers=auth_headers,
        json={"title": "Backend Developer", "company": "TestCo", "description": "Looking for Python, FastAPI, PostgreSQL and Docker experience. Bachelor's degree required."},
    )
    job_id = r2.json()["id"]

    r3 = client.post("/api/analyze", headers=auth_headers, json={"resume_id": resume_id, "job_id": job_id})
    assert r3.status_code == 201
    analysis = r3.json()
    assert analysis["overall_score"] > 0
    analysis_id = analysis["id"]

    r4 = client.get(f"/api/analysis/{analysis_id}", headers=auth_headers)
    assert r4.status_code == 200

    r5 = client.post("/api/interview/generate", headers=auth_headers, json={"analysis_id": analysis_id, "count": 4})
    assert r5.status_code == 201
    questions = r5.json()["questions"]
    assert len(questions) > 0

    q_id = questions[0]["id"]
    r6 = client.post("/api/interview/evaluate", headers=auth_headers, json={"question_id": q_id, "answer": "I built this using Python and FastAPI, improving performance by 30%."})
    assert r6.status_code == 200
    assert "score" in r6.json()["evaluation"]


def test_cannot_analyze_another_users_resume(client, auth_headers):
    content = make_docx_bytes("Owner Resume\nowner@example.com\nSKILLS\nPython")
    r = client.post("/api/resumes/upload", headers=auth_headers, files={"file": ("r.docx", content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    resume_id = r.json()["id"]

    client.post("/api/auth/register", json={"name": "Intruder", "email": "intruder@test.com", "password": "Password123"})
    r2 = client.post("/api/auth/login", json={"email": "intruder@test.com", "password": "Password123"})
    other_headers = {"Authorization": f"Bearer {r2.json()['access_token']}"}

    r3 = client.get(f"/api/resumes/{resume_id}", headers=other_headers)
    assert r3.status_code == 404


def test_demo_analyze_requires_no_auth(client):
    r = client.get("/api/demo/analyze")
    assert r.status_code == 200
    assert "match" in r.json()
