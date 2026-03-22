# REST API - Domain-Driven Design (DDD)

Este é um projeto de uma REST API construída com **FastAPI** utilizando a arquitetura **Domain-Driven Design (DDD)**. Ele inclui configurações para banco de dados relacional com PostgreSQL (usando SQLAlchemy e asyncpg), autenticação (PyJWT e bcrypt), além de monitoramento métrico com **Prometheus** e **Grafana**.

## Tecnologias e Bibliotecas Utilizadas
- **FastAPI**: Framework web de alta performance para a construção de APIs.
- **Uvicorn**: Servidor ASGI leve para rodar o FastAPI.
- **SQLAlchemy & Asyncpg**: ORM e conector assíncrono para o PostgreSQL.
- **Pydantic**: Usado para Settings e validação de dados.
- **PyJWT & Bcrypt**: Para autenticação e hash de senhas.
- **Docker & Docker Compose**: Para containerização da aplicação e serviços dependentes (banco, Prometheus, Grafana).
- **Pytest**: Para testes automatizados e relatórios de cobertura (pytest-cov, pytest-asyncio).
- **Prometheus & Grafana**: Para instrumentação e visualização de métricas da API.

## Estrutura do Projeto

```text
.
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
├── app/
│   ├── __init__.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── dtos/
│   │   │   ├── __init__.py
│   │   │   ├── catalog.py
│   │   │   ├── health.py
│   │   │   └── user.py
│   │   └── use_cases/
│   │       ├── __init__.py
│   │       ├── category_use_cases.py
│   │       ├── movie_use_cases.py
│   │       └── user_use_cases.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   ├── catalog.py
│   │   │   └── user.py
│   │   ├── exceptions/
│   │   │   ├── __init__.py
│   │   │   └── base.py
│   │   └── repositories/
│   │       ├── __init__.py
│   │       ├── catalog_repository.py
│   │       └── user_repository.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   └── database.py
│   │   ├── debugger.py
│   │   ├── logger.py
│   │   ├── orm/
│   │   │   ├── __init__.py
│   │   │   ├── catalog.py
│   │   │   └── user.py
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── catalog_repository_impl.py
│   │   │   └── user_repository_impl.py
│   │   └── security/
│   │       ├── __init__.py
│   │       └── security.py
│   └── presentation/
│       ├── __init__.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── api.py
│       │   ├── auth.py
│       │   ├── deps.py
│       │   ├── endpoints.py
│       │   └── routes/
│       │       ├── __init__.py
│       │       ├── categories.py
│       │       └── movies.py
│       ├── dependencies/
│       │   └── __init__.py
│       ├── exceptions/
│       │   ├── __init__.py
│       │   └── api_errors.py
│       └── main.py
├── docker-compose.yml
├── generate_traffic.py
├── grafana_dashboard.json
├── logs/
│   └── 15-03-2026_rest_api.log
├── prometheus/
│   └── prometheus.yml
├── pytest.ini
├── requirements.txt
└── test/
    ├── conftest.py
    ├── test_api_auth.py
    ├── test_api_deps.py
    ├── test_api_endpoints.py
    ├── test_api_routes_categories.py
    ├── test_api_routes_movies.py
    ├── test_core_debugger.py
    ├── test_core_logger.py
    ├── test_core_security.py
    ├── test_db_database.py
    └── test_main.py
```

A aplicação principal fica no diretório `app/` e segue uma arquitetura em camadas estruturada nos princípios de Domain-Driven Design (DDD):
- `app/domain/`: Regras de negócio, entidades e abstrações de repositórios.
- `app/application/`: Casos de uso e lógica orquestradora da aplicação.
- `app/infrastructure/`: Implementação de repositórios, conexão com banco de dados e outros serviços externos.
- `app/presentation/`: Controladores (routers), schemas de entrada/saída (DTOs) e injeção de dependências para o FastAPI.

Outros diretórios e arquivos importantes:
- `test/`: Diretório contendo todos os testes da aplicação.
- `logs/`: Diretório para armazenamento dos logs de execução.
- `prometheus/` e `grafana_dashboard.json`: Configurações voltadas ao monitoramento de métricas do sistema.
- `generate_traffic.py`: Script para gerar requisições de teste e avaliar como a aplicação resiste sob carga.
- `.env.example`: Exemplo de arquivo de variáveis de ambiente. Você deve criar um `.env` local baseado neste.

## Como Executar

O projeto e as integrações podem ser executados com Docker Compose.

1. Clone e acesse o diretório do projeto:
   ```bash
   git clone https://github.com/sendreto/rest-api-ddd.git
   cd rest-api-ddd
   ```

2. Crie e configure o arquivo de variáveis de ambiente:
   ```bash
   cp .env.example .env
   # Edite o .env se necessário
   ```

3. Suba o ambiente utilizando Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
   *Isso irá construir a API e subir todos os serviços necessários.*

4. A API estará acessível em: `http://localhost:8000/docs` (onde você pode consultar a documentação interativa gerada pelo Swagger UI do FastAPI).

## Como Executar Testes e Ferramentas

Você também pode utilizar ferramentas locais e os testes unitários. Recomendamos criar um ambiente virtual (venv).

1. Crie o ambiente virtual e ative:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Executar o **Pytest**:
   ```bash
   pytest
   ```
   *Para executar também a cobertura de código, verifique o arquivo `pytest.ini` ou rode `pytest --cov=app`.*

4. Executar o **Flake8** (Linter e análise estática):
   ```bash
   flake8 app/ test/
   ```

### Análise Estática com SonarQube

-   **SonarQube:** `http://localhost:9001` (login padrão: `admin`/`admin`)

O SonarQube avalia o código em busca de bugs, vulnerabilidades, débitos técnicos e code smells. Para enviar os dados para o painel de métricas do SonarQube local:

1. Gere o relatório XML de cobertura de testes na raiz do projeto:
   ```bash
   python3 -m pytest --cov=app --cov-report=xml test/
   ```

2. Execute o scanner do SonarQube via Docker:
   ```bash
   docker run \
       --network=host \
       -v $(pwd):/usr/src \
       sonarsource/sonar-scanner-cli \
       -Dsonar.projectKey=rest-api-ddd \
       -Dsonar.sources=. \
       -Dsonar.host.url=http://localhost:9001 \
       -Dsonar.login=admin \
       -Dsonar.password=admin
   ```

## Monitoramento e Gerador de Tráfego

Para acompanhar as métricas em tempo real:
- **Prometheus** está configurado para coletar os dados disponibilizados pela API.
- Recomenda-se importar o arquivo `grafana_dashboard.json` para facilitar a visualização de métricas de tráfego, erro e latência no Grafana.

Para testar como a API lida com demandas altas, você pode utilizar o script de estresse:
```bash
python generate_traffic.py
```
*(Nota: O script foi ajustado em commits anteriores para realizar 10k requisições, simulando carga na API).*
