# Production RAG Application

A production-grade Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents, extract texts, generate vector embeddings, and chat with their documents using an LLM.

## Architecture & Tech Stack

This project uses a modern, modular architecture suitable for startup and enterprise deployments:

- **Frontend**: Next.js 15 (React), Tailwind CSS, TypeScript
- **Backend API**: FastAPI (Python), SQLAlchemy ORM, Alembic
- **Background Worker**: `arq` (Redis-based async task queue)
- **Database**: PostgreSQL with `pgvector` extension for vector similarity search
- **Message Broker**: Redis
- **AI/Embeddings**: OpenAI API (Models: `text-embedding-3-small`, `gpt-4o-mini`)
- **Infrastructure**: Fully Dockerized with `docker-compose`

## Project Structure

```
├── backend/          # FastAPI server, background workers, and RAG logic
├── frontend/         # Next.js UI
├── infra/            # Docker Compose orchestration
├── .env.example      # Environment variable template
└── README.md
```

## Local Development Setup

### Prerequisites
- Docker & Docker Compose
- An active OpenAI API Key

### 1. Configure Environment Variables
Copy the template environment file:
```bash
cp .env.example .env
```
Open `.env` and insert your `OPENAI_API_KEY`.

### 2. Start the Infrastructure
Use Docker Compose to spin up the API, Worker, Frontend, PostgreSQL, and Redis containers.
```bash
cd infra
docker-compose up --build -d
```

### 3. Run Database Migrations
Initialize the database schemas and the `pgvector` extension:
```bash
docker exec rag_api bash -c "alembic upgrade head"
```

### 4. Access the Application
- **Frontend UI**: http://localhost:3000
- **Backend API Docs**: http://localhost:8000/docs
- **Database**: `localhost:5432` (User/Pass: `postgres`)

---

## Deployment to Production

To deploy this application to a cloud VM (like AWS EC2 or DigitalOcean Droplet):

1. **Provision Server**: Start an Ubuntu 22.04+ server with Docker installed.
2. **Clone Repo**: Pull this code onto the server.
3. **Configure Settings**: Create the `.env` file with secure database passwords and your API key.
4. **Update API Endpoint**: In `infra/docker-compose.yml`, change the `NEXT_PUBLIC_API_URL` under the `frontend` service to point to your server's public IP/Domain (e.g., `http://<SERVER_IP>:8000/api/v1`).
5. **Run**: Execute `docker-compose up --build -d` inside the `infra` directory.
6. **Migrate**: Run the alembic migration command shown above.

*(Recommended: Place the frontend and API behind an Nginx reverse proxy with Let's Encrypt SSL certificates for HTTPS).*
