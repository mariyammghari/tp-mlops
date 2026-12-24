import os
import secrets
from unittest.mock import patch
from fastapi.testclient import TestClient
import fastapi_app
import flask_app

with patch.dict(os.environ, API_KEY=secrets.token_urlsafe(32)):
    from api import main_securisee as api

body = dict(montant=1800, anciennete=30, freq_24h=4, nuit=1)
headers = {"X-API-Key": api.CLE_API}
client = TestClient(api.app)
url = "/v1/predict"


def test_comparaison():
    data = dict(body, montant="abc")
    for app, status in [(flask_app.app.test_client(), 500), (TestClient(fastapi_app.app), 422)]:
        r = app.post("/predict", json=data)
        print(type(app).__name__, "montant=abc", r.status_code, r.data[:120] if status == 500 else r.json())
        assert r.status_code == status


def test_controles(monkeypatch, caplog):
    caplog.set_level("INFO", logger="fraude-api")
    monkeypatch.setattr(api, "LIMITE", 4)
    api.appels.clear()
    assert client.get("/health").status_code == 200
    assert client.get("/v1/model-info").status_code == 401
    assert client.post(url, json=body).status_code == 401
    assert client.post(url, json=body, headers={"X-API-Key":"invalide"}).status_code == 401
    assert client.get(url).status_code == 405
    assert client.get("/absent").status_code == 404
    assert client.get("/v1/model-info", headers=headers).status_code == 200
    for data in [dict(body, nuit=7), dict(body, montant=-5)]:
        assert client.post(url, json=data, headers=headers).status_code == 422
    r = client.post(url, json=body, headers=headers)
    print(r.json())
    assert r.json()["probabilite"] == .8899
    assert r.json()["id_requete"] in caplog.text
    assert api.CLE_API not in caplog.text
    assert client.post(url, json=body, headers=headers).status_code == 429
    api.appels.clear()
    with patch.object(api.modele, "predict_proba", side_effect=RuntimeError("interne")):
        r = TestClient(api.app, raise_server_exceptions=False).post(url, json=body, headers=headers)
        assert r.status_code == 500 and "interne" not in r.text
