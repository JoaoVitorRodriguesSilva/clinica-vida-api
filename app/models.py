from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class Prioridade(str, Enum):
    EMERGENCIA = "emergencia"
    PREFERENCIAL = "preferencial"  # idosos, gestantes, pessoas com deficiência
    NORMAL = "normal"


class PacienteEntrada(BaseModel):
    nome: str = Field(min_length=3, max_length=100)
    cpf: str = Field(pattern=r"^\d{11}$", description="Somente números")
    data_nascimento: date
    telefone: str | None = None


class Paciente(PacienteEntrada):
    id: int


class EntradaFila(BaseModel):
    paciente_id: int
    prioridade: Prioridade = Prioridade.NORMAL


class PosicaoFila(BaseModel):
    posicao: int
    paciente: Paciente
