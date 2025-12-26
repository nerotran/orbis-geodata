def test_list_nations_empty(client):
    response = client.get("/api/nations")
    assert response.status_code == 200
    assert response.json() == []


def test_create_nation(client):
    nation_data = {
        "key": "rome",
        "display_name": "Roman Empire",
        "color": "#8B0000",
        "category": "empire",
        "region": "mediterranean",
        "founded_year": -753,
    }

    response = client.post("/api/nations", json=nation_data)
    assert response.status_code == 201

    data = response.json()
    assert data["key"] == "rome"
    assert data["display_name"] == "Roman Empire"
    assert data["id"] is not None


def test_get_nation(client):
    # Create first
    client.post("/api/nations", json={
        "key": "rome",
        "display_name": "Roman Empire",
    })

    # Get
    response = client.get("/api/nations/rome")
    assert response.status_code == 200
    assert response.json()["key"] == "rome"


def test_get_nation_not_found(client):
    response = client.get("/api/nations/nonexistent")
    assert response.status_code == 404


def test_create_duplicate_nation(client):
    nation_data = {"key": "rome", "display_name": "Roman Empire"}

    client.post("/api/nations", json=nation_data)
    response = client.post("/api/nations", json=nation_data)

    assert response.status_code == 409


def test_update_nation(client):
    client.post("/api/nations", json={
        "key": "rome",
        "display_name": "Roman Empire",
    })

    response = client.patch("/api/nations/rome", json={
        "color": "#FF0000",
    })

    assert response.status_code == 200
    assert response.json()["color"] == "#FF0000"


def test_delete_nation(client):
    client.post("/api/nations", json={
        "key": "rome",
        "display_name": "Roman Empire",
    })

    response = client.delete("/api/nations/rome")
    assert response.status_code == 204

    response = client.get("/api/nations/rome")
    assert response.status_code == 404
