def test_services_returned_as_json(client):
    r = client.get("/services")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 4
    assert {"id", "name", "description", "price"} <= set(data[0])