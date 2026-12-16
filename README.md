# Clínica Vida+ API

API REST em Python para a **Clínica Vida+**: cadastro de pacientes e fila de atendimento com prioridade.

O projeto nasceu do Projeto Integrado do curso de Análise e Desenvolvimento de Sistemas. A versão original era um programa de terminal; aqui ele virou uma API back-end com validação de dados e testes automatizados.

## Funcionalidades

- Cadastro, listagem, consulta e remoção de pacientes
- Validação de dados (CPF com 11 dígitos, nome, data de nascimento) e bloqueio de CPF duplicado
- Fila de atendimento com três níveis de prioridade: `emergencia`, `preferencial` e `normal`
- Dentro da mesma prioridade, vale a ordem de chegada
- Documentação interativa gerada automaticamente (Swagger)
- Testes automatizados com pytest

## Tecnologias

- Python 3.10+
- FastAPI e Pydantic
- Uvicorn
- pytest

## Como rodar

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Depois, abra **http://127.0.0.1:8000/docs** para testar todas as rotas pelo navegador.

Para rodar os testes:

```bash
pytest
```

## Rotas

| Método | Rota | O que faz |
|--------|------|-----------|
| POST | `/pacientes` | Cadastra um paciente |
| GET | `/pacientes` | Lista todos os pacientes |
| GET | `/pacientes/{id}` | Consulta um paciente |
| DELETE | `/pacientes/{id}` | Remove um paciente (se não estiver na fila) |
| POST | `/fila` | Coloca um paciente na fila com uma prioridade |
| GET | `/fila` | Mostra a fila na ordem de atendimento |
| POST | `/fila/chamar` | Chama o próximo paciente |

### Exemplo

```bash
curl -X POST http://127.0.0.1:8000/pacientes \
  -H "Content-Type: application/json" \
  -d '{"nome": "Maria Souza", "cpf": "12345678901", "data_nascimento": "1990-05-10"}'
```

## Como a fila funciona

A fila usa um **heap** (`heapq`). Cada paciente entra como `(prioridade, ordem_de_chegada, id)`, então o heap sempre devolve primeiro a maior prioridade e, em caso de empate, quem chegou antes. Inserir e chamar custam O(log n).

## Desenvolvimento com IA

Desenvolvi este projeto com apoio do **Claude Code**: usei a IA para revisar a estrutura da API, sugerir casos de teste e documentar as rotas. A modelagem da fila e as regras de negócio vieram do Projeto Integrado.

## Próximos passos

- Salvar os dados em banco (SQLite ou PostgreSQL)
- Autenticação para recepcionistas e médicos
- Agendamento de consultas
