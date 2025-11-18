# Climate Data API

Piattaforma multi-servizio per l'analisi di dati climatici. Costruita per per prepararmi a lavorare con Python, FastAPI, machine learning e infrastruttura cloud.

## Architettura

```
┌─────────────────┐      HTTP       ┌─────────────────┐
│   API Service   │ ◄──────────────►│   ML Service    │
│   (FastAPI)     │                 │   (FastAPI)     │
│   Port 8000     │                 │   Port 8001     │
└────────┬────────┘                 └────────┬────────┘
         │                                   │
         │                                   │
         ▼                                   ▼
┌─────────────────┐                 ┌─────────────────┐
│  PostgreSQL 18  │                 │ Trained Model   │
│   (Database)    │                 │   (joblib)      │
└─────────────────┘                 └─────────────────┘
```

Due servizi separati che comunicano via HTTP:
- **API Service**: gestisce dati climatici (location, measurements) e espone REST API
- **ML Service**: esegue training e inference per predizioni di temperatura
- **PostgreSQL**: database relazionale per persistenza dati
- **Comunicazione**: HTTP REST tra i servizi (configurabile via environment variables)

## Tech Stack

**Backend:**
- Python 3.12+
- FastAPI (framework web asincrono)
- SQLAlchemy 2.0 (ORM)
- Pydantic (validazione)
- Alembic (migrations)

**Machine Learning:**
- scikit-learn (LinearRegression per predizioni)
- joblib (serializzazione modelli)
- numpy, pandas (data processing)

**Infrastructure:**
- Docker + Docker Compose (containerizzazione)
- Terraform (Infrastructure as Code per AWS)
- GitHub Actions (CI/CD pipeline)
- AWS (EC2, VPC, Security Groups)

**Database:**
- PostgreSQL 18

**Testing:**
- pytest (unit e integration tests)
- coverage report

## Funzionalità implementate

**API Service:**
- CRUD completo per location e measurements
- Upload CSV per batch import di misurazioni
- Endpoint statistiche (AVG, MIN, MAX, COUNT) con filtri
- Integrazione con ML Service per predizioni
- Health check e monitoring endpoints
- Migrations automatiche con Alembic

**ML Service:**
- Training modello LinearRegression su dati storici
- Inference endpoint per predizioni temperatura
- Serializzazione modello con joblib
- Singleton pattern per caricamento modello
- Health check endpoint

**DevOps:**
- Docker Compose per orchestrazione locale
- Terraform per deploy su AWS (VPC, EC2, Security Groups)
- GitHub Actions CI/CD:
  - Unit tests per entrambi i servizi
  - Integration tests end-to-end
  - Build e push immagini Docker su Docker Hub
  - Deploy automatico su EC2
  - Security scan con Trivy

**Database:**
- PostgreSQL 
- Migrations gestite con Alembic
- Models: Location, Measurement, Prediction

## Quick Start

1. Clona il repository e configura le variabili d'ambiente:
```bash
cp .env.example .env
# Modifica .env con i tuoi valori
```

2. Avvia tutti i servizi con Docker Compose:
```bash
docker compose up -d
```

3. Verifica che tutto funzioni:
```bash
# Health check API Service
curl http://localhost:8000/health

# Health check ML Service
curl http://localhost:8001/health

# Documentazione interattiva
open http://localhost:8000/docs
```

La documentazione Swagger è disponibile su `http://localhost:8000/docs` per esplorare tutti gli endpoint disponibili.

## Struttura del progetto

```
climate-data_api_demo/
├── services/
│   ├── api/                   # API Service (FastAPI)
│   │   ├── app/               # Codice applicazione
│   │   ├── tests/             # Unit e integration tests
│   │   ├── alembic/           # Database migrations
│   │   └── Dockerfile
│   └── ml-service/            # ML Service (FastAPI)
│       ├── app/               # Codice applicazione
│       ├── models/            # Modelli ML serializzati
│       ├── tests/             # Tests
│       └── Dockerfile
├── infrastructure/
│   └── terraform/             # Terraform configuration (AWS)
├── .github/
│   └── workflows/
│       └── ci-cd.yml          # GitHub Actions pipeline
├── docker-compose.yml         # Orchestrazione locale
└── .env.example               # Template variabili d'ambiente
```

## Development

**Esegui migrations:**
```bash
docker compose exec api alembic upgrade head
```

**Esegui training modello**
```bash
docker compose exec ml-service python -m app.utils.train_model
# Oppure
docker compose exec ml-service python app/utils/train_model.py
```

**Esegui tests:**
```bash
# Unit tests API
docker compose exec api pytest

# Unit tests ML Service
docker compose exec ml-service pytest

# Con coverage report
docker compose exec api pytest --cov=app --cov-report=html
```

**Visualizza logs:**
```bash
# Tutti i servizi
docker compose logs -f

# Singolo servizio
docker compose logs -f api
```

## Deployment AWS e pipeline CI/CD con Github Actions
Il progetto include configurazione Terraform per deploy su AWS:
- VPC con subnet pubblica
- 2 EC2 instances (una per servizio)
- Security Groups configurati
- GitHub Actions automatizza il deploy su push a main

Per deployare su AWS:
```bash
cd infrastructure/terraform
terraform init
terraform plan
terraform apply
```

La pipeline CI/CD su GitHub Actions esegue automaticamente:
1. Unit tests (API e ML Service)
2. Integration tests end-to-end
3. Security scan
4. Build immagini Docker
5. Push su Docker Hub
6. Deploy su EC2

## Note

Il progetto attualmente utilizza SQLAlchemy in modalità sincrona. In un'applicazione reale, bisognerebbe usare SQLAlchemy async con driver asyncpg per beneficiare del pattern async/await di FastAPI. 
In questo caso il refactor richiederebbe la conversione a `AsyncSession` e l'uso di `asyncpg` come driver PostgreSQL, con modifiche agli endpoint per usare `await` sulle operazioni database.
