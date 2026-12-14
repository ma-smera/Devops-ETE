import pytest

import app as cats_dogs


@pytest.fixture
def client():
    cats_dogs.votes.update({"cats": 0, "dogs": 0})
    cats_dogs.app.config["TESTING"] = True
    with cats_dogs.app.test_client() as c:
        yield c


def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Cats vs Dogs" in res.data


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_vote_for_cats(client):
    client.post("/vote/cats")
    assert client.get("/api/votes").get_json() == {"cats": 1, "dogs": 0}


def test_vote_for_dogs(client):
    client.post("/vote/dogs")
    client.post("/vote/dogs")
    assert client.get("/api/votes").get_json() == {"cats": 0, "dogs": 2}


def test_unknown_animal_is_rejected(client):
    res = client.post("/vote/birds")
    assert res.status_code == 404


def test_total_votes(client):
    client.post("/vote/cats")
    client.post("/vote/dogs")
    client.post("/vote/dogs")
    assert client.get("/api/total").get_json() == {"total": 3}
    assert b"Total votes:</b> 3" in client.get("/").data
