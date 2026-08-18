def test_transaction_history_retrieval(client, admin_auth_headers):
    response = client.get("/api/transactions", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3 # Stock In, Stock Out, Transfer recorded from inventory tests

def test_transaction_filtering_by_type(client, admin_auth_headers):
    response = client.get("/api/transactions?transaction_type=STOCK_IN", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    for tx in data:
        assert tx["transaction_type"] == "STOCK_IN"
