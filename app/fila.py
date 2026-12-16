"""Fila de atendimento com prioridade.

Pacientes com prioridade maior são chamados primeiro. Dentro da mesma
prioridade, vale a ordem de chegada (FIFO).
"""

import heapq
from itertools import count

from app.models import Prioridade

# Quanto menor o número, mais cedo o paciente é chamado.
ORDEM_PRIORIDADE = {
    Prioridade.EMERGENCIA: 0,
    Prioridade.PREFERENCIAL: 1,
    Prioridade.NORMAL: 2,
}


class FilaAtendimento:
    def __init__(self) -> None:
        self._heap: list[tuple[int, int, int]] = []
        self._chegada = count()

    def entrar(self, paciente_id: int, prioridade: Prioridade) -> None:
        item = (ORDEM_PRIORIDADE[prioridade], next(self._chegada), paciente_id)
        heapq.heappush(self._heap, item)

    def chamar_proximo(self) -> int | None:
        """Remove e devolve o id do próximo paciente, ou None se a fila estiver vazia."""
        if not self._heap:
            return None
        return heapq.heappop(self._heap)[2]

    def contem(self, paciente_id: int) -> bool:
        return any(item[2] == paciente_id for item in self._heap)

    def listar(self) -> list[int]:
        """Ids dos pacientes na ordem em que serão chamados."""
        return [item[2] for item in sorted(self._heap)]

    def __len__(self) -> int:
        return len(self._heap)
