import web2


def test_root_redirects_home(client):
    r = client.get("/")
    assert r.status_code == 302
    assert "/home" in r.headers["Location"]


def test_home_page(client):
    r = client.get("/home")
    assert r.status_code == 200
    assert b"Welcome to my room!" in r.data


def test_item_page(client):
    r = client.get("/item/planner")
    assert r.status_code == 200
    assert b"Sri Kl planner" in r.data


def test_item_monkey_shows_plush(client):
    r = client.get("/item/monkey")
    assert r.status_code == 200
    assert b"monkey.webp" in r.data


def test_unknown_item_404(client):
    r = client.get("/item/nope")
    assert r.status_code == 404
    assert b"wandered off the map" in r.data


def test_unknown_route_404(client):
    r = client.get("/nope")
    assert r.status_code == 404


def test_login_wrong_password(client):
    r = client.post("/admin", data={"name": "admin", "pwd": "wrong"})
    assert r.status_code == 200
    assert b"Invalid credentials" in r.data
    assert b"Attempts left: 2" in r.data


def test_login_success_and_logout(client):
    r = client.post("/admin", data={"name": "admin", "pwd": "admin"})
    assert r.status_code == 302
    r = client.get("/admin")
    assert r.status_code == 200
    assert b"No reviews yet." in r.data
    r = client.get("/logout")
    assert r.status_code == 302
    r = client.get("/admin")
    assert b"Admin Login" in r.data


def test_review_invalid_rating(client):
    r = client.post("/review", data={"name": "X", "rating": "9", "comments": ""})
    assert r.status_code == 200
    assert b"Please choose a rating from 1 to 5" in r.data
    with web2.app.app_context():
        assert web2.Review.query.count() == 0


def test_review_submission_single(client):
    r = client.post("/review", data={"name": "Tester", "rating": "4", "comments": "Nice site"})
    assert r.status_code == 200
    assert b"Review submitted under name, Tester" in r.data
    with web2.app.app_context():
        review = web2.Review.query.one()
        assert review.rating == 4
        assert review.comment == "Nice site"
    r = client.get("/review")
    assert b"Review submitted" in r.data
    with web2.app.app_context():
        assert web2.Review.query.count() == 1


def _add_review():
    with web2.app.app_context():
        web2.db.session.add(web2.Review(name="A", rating=5, comment=""))
        web2.db.session.commit()
        return web2.Review.query.one().id


def test_delete_requires_login(client):
    rid = _add_review()
    r = client.post(f"/admin/delete/{rid}")
    assert r.status_code == 302
    with web2.app.app_context():
        assert web2.Review.query.count() == 1


def test_delete_logged_in(client):
    client.post("/admin", data={"name": "admin", "pwd": "admin"})
    rid = _add_review()
    r = client.post(f"/admin/delete/{rid}")
    assert r.status_code == 302
    with web2.app.app_context():
        assert web2.Review.query.count() == 0


def test_delete_bogus_id_404(client):
    client.post("/admin", data={"name": "admin", "pwd": "admin"})
    r = client.post("/admin/delete/99999")
    assert r.status_code == 404
