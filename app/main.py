"""API da Clínica Vida+: cadastro de pacientes e fila de atendimento."""

from fastapi import FastAPI, HTTPException, status

from app.fila import FilaAtendimento
from app.models import EntradaFila, Paciente, PacienteEntrada, PosicaoFila

app = FastAPI(
    title="Clínica Vida+ API",
    description="Cadastro de pacientes e fila de atendimento com prioridade.",
    version="1.0.0",
)

# Armazenamento em memória (os dados somem ao reiniciar o servidor).
pacientes: dict[int, Paciente] = {}
fila = FilaAtendimento()
_proximo_id = 1


def _buscar_paciente(paciente_id: int) -> Paciente:
    paciente = pacientes.get(paciente_id)
    if paciente is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Paciente não encontrado")
    return paciente


# ---------- Pacientes ----------

@app.post("/pacientes", response_model=Paciente, status_code=status.HTTP_201_CREATED)
def cadastrar_paciente(dados: PacienteEntrada) -> Paciente:
    global _proximo_id
    if any(p.cpf == dados.cpf for p in pacientes.values()):
        raise HTTPException(status.HTTP_409_CONFLICT, "CPF já cadastrado")
    paciente = Paciente(id=_proximo_id, **dados.model_dump())
    pacientes[paciente.id] = paciente
    _proximo_id += 1
    return paciente


@app.get("/pacientes", response_model=list[Paciente])
def listar_pacientes() -> list[Paciente]:
    return list(pacientes.values())


@app.get("/pacientes/{paciente_id}", response_model=Paciente)
def obter_paciente(paciente_id: int) -> Paciente:
    return _buscar_paciente(paciente_id)


@app.delete("/pacientes/{paciente_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_paciente(paciente_id: int) -> None:
    _buscar_paciente(paciente_id)
    if fila.contem(paciente_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Paciente está na fila de atendimento")
    del pacientes[paciente_id]


# ---------- Fila de atendimento ----------

@app.post("/fila", response_model=PosicaoFila, status_code=status.HTTP_201_CREATED)
def entrar_na_fila(entrada: EntradaFila) -> PosicaoFila:
    paciente = _buscar_paciente(entrada.paciente_id)
    if fila.contem(paciente.id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Paciente já está na fila")
    fila.entrar(paciente.id, entrada.prioridade)
    posicao = fila.listar().index(paciente.id) + 1
    return PosicaoFila(posicao=posicao, paciente=paciente)


@app.get("/fila", response_model=list[PosicaoFila])
def ver_fila() -> list[PosicaoFila]:
    return [
        PosicaoFila(posicao=i, paciente=pacientes[pid])
        for i, pid in enumerate(fila.listar(), start=1)
    ]


@app.post("/fila/chamar", response_model=Paciente)
def chamar_proximo() -> Paciente:
    paciente_id = fila.chamar_proximo()
    if paciente_id is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "A fila está vazia")
    return pacientes[paciente_id]
