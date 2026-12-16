import pytest
from fastapi.testclient import TestClient

from app import main
from app.fila import FilaAtendimento


@pytest.fixture(autouse=True)
def limpar_dados():
    main.pacientes.clear()
    main.fila = FilaAtendimento()
    main._proximo_id = 1


client = TestClient(main.app)


def cadastrar(nome: str, cpf: str) -> int:
    resposta = client.post(
        "/pacientes",
        json={"nome": nome, "cpf": cpf, "data_nascimento": "1990-05-10"},
    )
    assert resposta.status_code == 201
    return resposta.json()["id"]


def test_cadastrar_e_buscar_paciente():
    paciente_id = cadastrar("Maria Souza", "12345678901")
    resposta = client.get(f"/pacientes/{paciente_id}")
    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Maria Souza"


def test_cpf_duplicado_retorna_409():
    cadastrar("Maria Souza", "12345678901")
    resposta = client.post(
        "/pacientes",
        json={"nome": "Outra Pessoa", "cpf": "12345678901", "data_nascimento": "2000-01-01"},
    )
    assert resposta.status_code == 409


def test_cpf_invalido_retorna_422():
    resposta = client.post(
        "/pacientes",
        json={"nome": "Maria Souza", "cpf": "123", "data_nascimento": "1990-05-10"},
    )
    assert resposta.status_code == 422


def test_fila_respeita_prioridade_e_ordem_de_chegada():
    ana = cadastrar("Ana Lima", "11111111111")
    bruno = cadastrar("Bruno Reis", "22222222222")
    carla = cadastrar("Carla Dias", "33333333333")
    davi = cadastrar("Davi Melo", "44444444444")

    client.post("/fila", json={"paciente_id": ana, "prioridade": "normal"})
    client.post("/fila", json={"paciente_id": bruno, "prioridade": "preferencial"})
    client.post("/fila", json={"paciente_id": carla, "prioridade": "normal"})
    client.post("/fila", json={"paciente_id": davi, "prioridade": "emergencia"})

    ordem = [client.post("/fila/chamar").json()["id"] for _ in range(4)]
    assert ordem == [davi, bruno, ana, carla]


def test_chamar_com_fila_vazia_retorna_404():
    assert client.post("/fila/chamar").status_code == 404


def test_paciente_nao_entra_duas_vezes_na_fila():
    paciente_id = cadastrar("Ana Lima", "11111111111")
    client.post("/fila", json={"paciente_id": paciente_id})
    resposta = client.post("/fila", json={"paciente_id": paciente_id})
    assert resposta.status_code == 409
