# Sistema de Gestao para Distribuidora de Agua e Bebidas

Aplicacao full stack para operacao comercial, estoque, financeiro e entregas de uma distribuidora.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL, Pydantic, JWT, pytest e logs estruturados.
- Frontend: React, TypeScript, Vite, Material UI, React Query e React Router.
- Infra: Docker, Docker Compose e GitHub Actions.

## Como executar

1. Copie `.env.example` para `.env` e ajuste os valores se necessario.
2. Suba os servicos:

```bash
docker compose --env-file .env.example up --build
```

3. Acesse:

- Frontend: http://localhost:5173
- Swagger/OpenAPI: http://localhost:8000/docs
- API: http://localhost:8000/api/v1

Usuario inicial:

- Email: `admin@crl.local`
- Senha: `admin123`

## Rodando localmente sem Docker

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
python -m app.seeds
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Testes

```bash
cd backend
pytest
```

```bash
cd frontend
npm run lint
```

## Modulos implementados

- Autenticacao JWT e RBAC por perfil.
- Cadastros de clientes, fornecedores, entregadores e produtos.
- Estoque com movimentacoes de entrada, saida, perdas e ajustes.
- Pedidos de venda com itens, status e entregador.
- Financeiro com caixas, movimentacoes, contas a pagar e receber.
- Dashboard gerencial com indicadores e graficos.
- Paginacao, filtros simples, tratamento global de erros e logs estruturados.

## Arquitetura

O backend segue uma organizacao em camadas:

- `domain`: entidades SQLAlchemy e enums de negocio.
- `application`: servicos de autenticacao, RBAC e casos de uso.
- `infrastructure`: banco, configuracoes, logs e seeds.
- `presentation`: rotas REST versionadas.

O frontend organiza telas por modulos e usa um cliente HTTP unico com React Query.
