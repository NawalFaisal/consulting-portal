INQUIRY = {
    "company_name": "Acme Lithium",
    "contact_name": "Jane Doe",
    "email": "jane@acme.com",
    "message": "We need a process review of our brine flowsheet.",
}


def test_create_returns_201(client):
    r = client.post("/inquiries", json=INQUIRY)
    assert r.status_code == 201
    assert r.json()["status"] == "New"


def test_created_inquiry_appears_in_list(client, admin_headers):
    client.post("/inquiries", json=INQUIRY)
    r = client.get("/inquiries", headers=admin_headers)
    assert r.status_code == 200
    assert INQUIRY["company_name"] in [i["company_name"] for i in r.json()]


def test_missing_field_returns_422(client):
    assert client.post("/inquiries", json={"company_name": "Acme"}).status_code == 422


def test_valid_status_update(client, admin_headers):
    created = client.post("/inquiries", json=INQUIRY).json()
    r = client.patch(
        f"/inquiries/{created['id']}",
        json={"status": "Contacted"},
        headers=admin_headers,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "Contacted"


def test_invalid_status_returns_400(client, admin_headers):
    created = client.post("/inquiries", json=INQUIRY).json()
    r = client.patch(
        f"/inquiries/{created['id']}",
        json={"status": "Cancelled"},
        headers=admin_headers,
    )
    assert r.status_code == 400