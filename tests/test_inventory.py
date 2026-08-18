def test_stock_in_operation(client, admin_auth_headers):
    payload = {
        "product_id": 1,
        "warehouse_id": 1,
        "quantity": 50,
        "reference_number": "PO-TEST-100",
        "notes": "Initial test intake"
    }
    response = client.post("/api/inventory/stock-in", json=payload, headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 50
    assert data["available_quantity"] == 50

def test_stock_out_operation(client, admin_auth_headers):
    payload = {
        "product_id": 1,
        "warehouse_id": 1,
        "quantity": 20,
        "reference_number": "SO-TEST-200",
        "notes": "Test stock out dispatch"
    }
    response = client.post("/api/inventory/stock-out", json=payload, headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 30 # 50 - 20 = 30

def test_insufficient_stock_out_fails(client, admin_auth_headers):
    payload = {
        "product_id": 1,
        "warehouse_id": 1,
        "quantity": 1000, # Available is only 30
        "reference_number": "SO-FAIL-001",
        "notes": "Overdraw attempt"
    }
    response = client.post("/api/inventory/stock-out", json=payload, headers=admin_auth_headers)
    assert response.status_code == 400
    assert "Insufficient available stock" in response.json()["detail"]

def test_stock_transfer_between_warehouses(client, admin_auth_headers):
    payload = {
        "product_id": 1,
        "from_warehouse_id": 1,
        "to_warehouse_id": 2,
        "quantity": 10,
        "reference_number": "TR-TEST-300",
        "notes": "Moving 10 units to Warehouse Beta"
    }
    response = client.post("/api/inventory/transfer", json=payload, headers=admin_auth_headers)
    assert response.status_code == 200
    assert "Successfully transferred 10" in response.json()["message"]

    # Verify destination warehouse inventory
    inv_res = client.get("/api/inventory?product_id=1&warehouse_id=2", headers=admin_auth_headers)
    inv_data = inv_res.json()
    assert len(inv_data) == 1
    assert inv_data[0]["quantity"] == 10
