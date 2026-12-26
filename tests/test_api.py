def test_register_and_login(client):
    body = {"username": "johan", "email": "jojo@mail.com", "password": "jhn111"}
    r = client.post("/users", json=body)
    assert r.status_code == 201
    assert "password_hash" not in r.get_json()
    assert r.get_json()["role"] == "customer"

    assert client.post("/users", json=body).status_code == 409
    assert client.post("/auth/login", json={
        "email": "jojo@mail.com", "password": "jhn111"}).status_code == 200
    assert client.post("/auth/login", json={
        "email": "jojo@mail.com", "password": "salah"}).status_code == 401


def test_register_missing_field(client):
    r = client.post("/users", json={"username": "x", "email": "x@mail.com"})
    assert r.status_code == 400


def test_get_user_not_found(client):
    assert client.get("/users/999").status_code == 404


def test_list_and_get_product(client, seed):
    r = client.get("/products")
    assert r.status_code == 200
    assert len(r.get_json()) == 2
    assert client.get(f"/products/{seed['p1']}").status_code == 200
    assert client.get("/products/999").status_code == 404


def test_create_product_validation(client, seed):
    good = {"name": "  Monitor  ", "price": 1500000, "stock": 3,
            "category_id": seed["category_id"]}
    r = client.post("/products", json=good)
    assert r.status_code == 201
    assert r.get_json()["name"] == "Monitor"

    assert client.post("/products", json={}).status_code == 400
    assert client.post("/products", json={**good, "price": -5}).status_code == 422
    assert client.post("/products", json={**good, "stock": -1}).status_code == 422
    assert client.post("/products", json={**good, "price": "mahal"}).status_code == 400
    assert client.post("/products", json={**good, "name": "a" * 101}).status_code == 422


def test_update_product_partial(client, seed):
    r = client.put(f"/products/{seed['p1']}", json={"price": 125000})
    assert r.status_code == 200
    data = r.get_json()
    assert data["price"] == 125000.0
    assert data["name"] == "Mouse"  
    assert data["stock"] == 10       
    assert client.put("/products/999", json={"price": 1}).status_code == 404


def test_delete_product_blocked_when_linked(client, seed):
    order = client.post("/orders", json={
        "user_id": seed["user_id"],
        "items": [{"product_id": seed["p1"], "quantity": 1}]})
    assert order.status_code == 201

    blocked = client.delete(f"/products/{seed['p1']}")
    assert blocked.status_code == 400
    assert client.get(f"/products/{seed['p1']}").status_code == 200 

    ok = client.delete(f"/products/{seed['p2']}")
    assert ok.status_code == 200
    assert client.get(f"/products/{seed['p2']}").status_code == 404


def test_category_crud(client, seed):
    r = client.post("/categories", json={"name": "Buku"})
    assert r.status_code == 201
    cid = r.get_json()["id"]

    assert client.post("/categories", json={"name": "Buku"}).status_code == 409
    assert client.post("/categories", json={"name": "  "}).status_code == 400

    r = client.put(f"/categories/{cid}", json={"description": "Semua buku"})
    assert r.status_code == 200
    assert r.get_json()["name"] == "Buku"

    assert client.delete(f"/categories/{cid}").status_code == 200
    assert client.get(f"/categories/{cid}").status_code == 404


def test_category_detail_has_products(client, seed):
    r = client.get(f"/categories/{seed['category_id']}")
    assert r.status_code == 200
    assert len(r.get_json()["products"]) == 2


def test_delete_category_with_products_conflict(client, seed):
    assert client.delete(f"/categories/{seed['category_id']}").status_code == 409

def test_create_order_reduces_stock(client, seed):
    r = client.post("/orders", json={
        "user_id": seed["user_id"],
        "items": [{"product_id": seed["p1"], "quantity": 2},
                  {"product_id": seed["p2"], "quantity": 1}]})
    assert r.status_code == 201
    data = r.get_json()
    assert len(data["items"]) == 2
    assert data["total"] == 2 * 100000 + 1 * 50000

    assert client.get(f"/products/{seed['p1']}").get_json()["stock"] == 8
    assert client.get(f"/products/{seed['p2']}").get_json()["stock"] == 4


def test_create_order_failures_do_not_change_stock(client, seed):
    too_many = client.post("/orders", json={
        "user_id": seed["user_id"],
        "items": [{"product_id": seed["p1"], "quantity": 1},
                  {"product_id": seed["p2"], "quantity": 999}]})
    assert too_many.status_code == 422
    assert client.get(f"/products/{seed['p1']}").get_json()["stock"] == 10 

    assert client.post("/orders", json={
        "user_id": 999, "items": [{"product_id": seed["p1"], "quantity": 1}]
    }).status_code == 404
    assert client.post("/orders", json={
        "user_id": seed["user_id"], "items": []}).status_code == 400


def test_list_get_delete_order(client, seed):
    r = client.post("/orders", json={
        "user_id": seed["user_id"],
        "items": [{"product_id": seed["p1"], "quantity": 1}]})
    oid = r.get_json()["id"]

    assert client.get("/orders").status_code == 400  
    r = client.get(f"/orders?user_id={seed['user_id']}")
    assert r.status_code == 200
    assert len(r.get_json()) == 1

    detail = client.get(f"/orders/{oid}")
    assert detail.status_code == 200
    assert detail.get_json()["items"][0]["product_name"] == "Mouse"

    assert client.delete(f"/orders/{oid}").status_code == 200
    assert client.get(f"/orders/{oid}").status_code == 404