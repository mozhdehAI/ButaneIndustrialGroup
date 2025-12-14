# Task Management API with MCP Server and Client

A complete task management system built with FastAPI, PostgreSQL, and MCP (Model Context Protocol) integration.

## Architecture

The system consists of three main components:

1. **FastAPI REST API** - Clean layered architecture (routes → services → repositories)
2. **MCP Server** - Exposes task management tools via stdio protocol
3. **MCP Client** - NLP-powered CLI that interprets natural language and calls MCP tools

## Project Structure

```
Boutan_Service4/
├── app/                    # FastAPI application
│   ├── routes/            # API endpoints
│   ├── services/          # Business logic
│   └── repositories/      # Database access
├── mcp_server/            # MCP server implementation
├── mcp_client/            # MCP client with NLP
└── requirements.txt
```

## Quick Start with Docker (Recommended)

The easiest way to run the project is using Docker Compose:

```bash
# Start all services (PostgreSQL + API)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

The API will be available at `http://localhost:8000`

**Note**: For the MCP client, you still need to run it locally (it's interactive):
```bash
python -m mcp_client.client
```

The client will connect to the API running in Docker.

## Manual Setup (Without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a PostgreSQL database named `tasks`:
```sql
CREATE DATABASE tasks;
```

3. Copy `.env.example` to `.env` and update with your database credentials:
```
DATABASE_URL=postgresql://postgres:mozhdeh@localhost:5432/tasks
OPENAI_API_KEY=your_openai_api_key_here
```

4. Run database migrations (the app will create tables automatically on first run):
```bash
python -m app.main
```

## Running the FastAPI Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## API Endpoints

- `GET /tasks` - List all tasks (optional `?status=pending` filter)
- `GET /tasks/{id}` - Get task by ID
- `POST /tasks` - Create a new task
- `PUT /tasks/{id}` - Update a task
- `PATCH /tasks/{id}` - Partially update a task
- `DELETE /tasks/{id}` - Delete a task

## Running the MCP Server

```bash
python -m mcp_server.server
```

The MCP server communicates via stdio protocol.

## Running the MCP Client

```bash
python -m mcp_client.client
```

The client provides a natural language interface. Examples:
- "show me the list of tasks please"
- "create a new task with the title 'Buy groceries'"
- "set the status of task number 5 to done"
- "delete task 3"

## Database Schema

**tasks table**:
- `id`: INTEGER PRIMARY KEY
- `title`: VARCHAR NOT NULL
- `description`: TEXT (nullable)
- `status`: VARCHAR (pending, in_progress, done, cancelled)
- `created_at`: TIMESTAMP
- `updated_at`: TIMESTAMP

## Docker Configuration

### Development (with hot reload)
```bash
docker-compose up
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables

In Docker, environment variables are set in `docker-compose.yml`. For local development, you can:

1. Create a `.env` file in the project root
2. Or set environment variables before running docker-compose:
```bash
export OPENAI_API_KEY=your_key_here
docker-compose up
```

**Docker Environment Variables:**
- `DATABASE_URL`: Automatically set to connect to PostgreSQL container
- `POSTGRES_PASSWORD`: Set in docker-compose.yml (default: mozhdeh)
- `OPENAI_API_KEY`: Optional, for MCP client NLP features

## GitHub Setup

To upload this project to GitHub:

1. **Install Git** (if not already installed):
   - Download from: https://git-scm.com/download/win
   - Or use: `winget install Git.Git`

2. **Initialize Git repository**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```

3. **Create a new repository on GitHub**:
   - Go to https://github.com/new
   - Create a new repository (don't initialize with README)

4. **Push to GitHub**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

**Note**: The `.env` file is already in `.gitignore` and won't be uploaded to GitHub.

