def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok", "db": "ok"}


# ---------------- API REST ----------------
def test_api_crud_completo(client):
    # CREATE
    r = client.post("/api/tareas", json={"titulo": "Montar Caddy", "descripcion": "con HTTPS"})
    assert r.status_code == 201
    tarea = r.get_json()
    tid = tarea["id"]
    assert tarea["titulo"] == "Montar Caddy"
    assert tarea["completada"] is False

    # READ
    assert client.get(f"/api/tareas/{tid}").get_json()["descripcion"] == "con HTTPS"
    assert len(client.get("/api/tareas").get_json()) == 1

    # UPDATE
    r = client.put(f"/api/tareas/{tid}", json={"completada": True})
    assert r.status_code == 200
    assert r.get_json()["completada"] is True

    # DELETE
    assert client.delete(f"/api/tareas/{tid}").status_code == 204
    assert client.get(f"/api/tareas/{tid}").status_code == 404


def test_api_titulo_obligatorio(client):
    assert client.post("/api/tareas", json={}).status_code == 400
    assert client.post("/api/tareas", json={"titulo": "   "}).status_code == 400


def test_api_404(client):
    r = client.put("/api/tareas/999", json={"titulo": "x"})
    assert r.status_code == 404
    assert "error" in r.get_json()


# ---------------- Interfaz web ----------------
def test_web_crear_editar_borrar(client):
    r = client.post("/tareas/nueva", data={"titulo": "Pipeline CI/CD"}, follow_redirects=True)
    assert r.status_code == 200
    assert "Pipeline CI/CD" in r.get_data(as_text=True)

    tid = client.get("/api/tareas").get_json()[0]["id"]

    r = client.post(
        f"/tareas/{tid}/editar",
        data={"titulo": "Pipeline CI/CD v2", "completada": "on"},
        follow_redirects=True,
    )
    html = r.get_data(as_text=True)
    assert "Pipeline CI/CD v2" in html
    assert client.get(f"/api/tareas/{tid}").get_json()["completada"] is True

    r = client.post(f"/tareas/{tid}/borrar", follow_redirects=True)
    assert r.status_code == 200
    assert client.get("/api/tareas").get_json() == []


def test_web_titulo_vacio(client):
    r = client.post("/tareas/nueva", data={"titulo": ""})
    assert r.status_code == 400
    assert "obligatorio" in r.get_data(as_text=True)


# ---------------- API: índice, filtros y datos de ejemplo ----------------
def test_api_indice(client):
    client.post("/api/tareas", json={"titulo": "a", "completada": True})
    client.post("/api/tareas", json={"titulo": "b"})
    r = client.get("/api/")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["estadisticas"] == {"total": 2, "completadas": 1, "pendientes": 1}
    assert "GET /tareas" in datos["endpoints"]


def test_api_filtro_completada(client):
    client.post("/api/tareas", json={"titulo": "hecha", "completada": True})
    client.post("/api/tareas", json={"titulo": "pendiente"})
    hechas = client.get("/api/tareas?completada=true").get_json()
    pendientes = client.get("/api/tareas?completada=false").get_json()
    assert [t["titulo"] for t in hechas] == ["hecha"]
    assert [t["titulo"] for t in pendientes] == ["pendiente"]


def test_seed_solo_si_vacia(app):
    runner = app.test_cli_runner()
    r1 = runner.invoke(args=["seed"])
    assert "insertados: 10" in r1.output
    r2 = runner.invoke(args=["seed"])
    assert "insertados: 0" in r2.output
