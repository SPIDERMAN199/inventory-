def test_create_product(client, admin_auth_headers):
    payload = {
        "sku": "PROD-TEST-999",
        "name": "Super Gaming Headset",
        "description": "7.1 Surround Sound Gaming Headset",
        "category_id": 1,
        "supplier_id": 1,
        "unit_price": 79.99,
        "reorder_level": 15,
        "unit": "units"
    }
    response = client.post("/api/products", json=payload, headers=admin_auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "PROD-TEST-999"
    assert data["name"] == "Super Gaming Headset"

def test_create_duplicate_sku_fails(client, admin_auth_headers):
    payload = {
        "sku": "TEST-SKU-001", # Already exists from conftest seed
        "name": "Duplicate SKU Item",
        "category_id": 1,
        "supplier_id": 1,
        "unit_price": 50.0,
        "reorder_level": 5,
        "unit": "pcs"
    }
    response = client.post("/api/products", json=payload, headers=admin_auth_headers)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]

def test_list_products_search(client, admin_auth_headers):
    response = client.get("/api/products?search=Gaming", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["sku"] == "PROD-TEST-999"
