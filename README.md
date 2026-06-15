# AI Software Factory Platform

<div align="center">

**Local-First Multi-Agent AI Software Engineering Platform**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14.0+-000000.svg)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg)](https://www.typescriptlang.org/)
[![Ollama](https://img.shields.io/badge/Ollama-Local-000000.svg)](https://ollama.ai/)

*A production-grade AI software engineer that understands your codebase and makes safe, reviewable changes.*

</div>

---

## 🎯 What This Platform Does

This is not a demo or a prototype. It's a **real, production-ready** AI software engineering platform that:

- **Acts like a senior engineer** - Understands architecture, debugs complex issues, suggests refactors, and generates complete features
- **Knows your code** - Deep repository understanding via AST parsing, dependency analysis, and semantic search
- **Works safely** - Isolated workspace with human approval before any change touches your source
- **Runs locally** - No code leaves your machine. Uses Ollama for LLM inference
- **Extensible by design** - Swap models, providers, or storage backends without rewriting business logic

### Target Ecosystems (Fully Supported)

| Backend | Frontend | ML/AI | Databases |
|---------|----------|-------|-----------|
| Python | JavaScript/TypeScript | PyTorch | PostgreSQL |
| FastAPI | React | TensorFlow | SQLite |
| Django | Next.js | LangChain | Redis |
| Flask | Node.js | LangGraph | MongoDB |

---

## 📋 System Requirements

### Minimum Hardware
- **CPU**: 2+ cores (4+ recommended)
- **RAM**: 6GB (8GB+ for larger projects)
- **Storage**: 10GB free space
- **GPU**: Optional (4GB+ VRAM speeds up inference)

### Software Requirements
- **Python** 3.11 or higher
- **Node.js** 18 or higher
- **Ollama** (latest version)
- **SQLite3** (built into Python)
- **Git** (for repository operations)

---

## 🚀 Quick Installation

### Step 1: Install Ollama and Pull Models

```bash
# macOS/Linux/WSL
curl -fsSL https://ollama.com/install.sh | sh

# Pull required models (approx 2GB total)
ollama pull qwen2.5-coder:3b      # Main coding model
ollama pull nomic-embed-text       # Embedding model

# Verify installation
ollama list
```

### Step 2: Clone and Setup Backend

```bash
# Clone repository
git clone https://github.com/yourusername/ai-software-factory.git
cd ai-software-factory

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install --upgrade pip
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env

# Edit .env with your settings (defaults work for local Ollama)
# For most users, defaults are sufficient
```

### Step 3: Setup Frontend

```bash
# From the project root
cd frontend
npm install

# Build the frontend
npm run build
```

### Step 4: Initialize Database

```bash
cd ../backend
python -m app.init_db

# Expected output:
# ✓ Database initialized
# ✓ Tables created
# ✓ Default configuration loaded
```

### Step 5: Launch the Platform

**Terminal 1 - Backend Server:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000 --host 0.0.0.0

# ✓ Backend running at http://localhost:8000
# ✓ API docs at http://localhost:8000/docs
```

**Terminal 2 - Frontend Server:**
```bash
cd frontend
npm run dev

# ✓ Frontend running at http://localhost:3000
```

**Open your browser to:** http://localhost:3000

---

## 🎮 Using the Platform

### 1. Create or Import a Project

From the dashboard:
- **New Project** → Choose type:
  - *Import Existing*: Analyze code from your filesystem
  - *Generate New*: Create a new project from description
  - *Clone Repository*: Git clone + analyze

### 2. Chat with the AI

The chatbot handles real engineering tasks:

```python
# Example conversation
User: "Review my authentication middleware for security issues"

AI: [Analyzes code] 
    "Found 3 issues:
     1. JWT secret loaded from env but no validation
     2. Session timeout too long (24h)
     3. Missing rate limiting on login endpoint
     
     Here's the fix with explanations..."
```

**What you can ask:**
- "Optimize this database query"
- "Generate unit tests for this function"
- "Explain this architecture pattern"
- "Find all places where we use deprecated APIs"
- "Create a new REST endpoint for user profiles"
- "Refactor this class to follow SOLID principles"

### 3. Review and Approve Changes

The platform **never modifies your source directly**:

1. **Request change** → AI analyzes and plans
2. **Workspace created** → Isolated copy of your code
3. **AI implements** → Changes applied to workspace
4. **Validation runs** → Syntax, imports, types checked
5. **Reviewer analyzes** → Quality assessment
6. **You review diff** → See exactly what changed
7. **Approve/Reject** → You control final application

```
┌──────────────────────────────────────────┐
│         APPROVAL WORKFLOW                │
├──────────────────────────────────────────┤
│ Modified Files: 3                        │
│                                          │
│ 📄 src/auth/middleware.py                │
│    +45 lines  -12 lines                  │
│                                          │
│ 📄 src/auth/jwt.py                       │
│    +23 lines   -8 lines                  │
│                                          │
│ 📄 tests/test_auth.py                    │
│    +67 lines   -0 lines                  │
│                                          │
│ Validation: ✓ PASSED                     │
│ Reviewer: APPROVED (95% confidence)      │
│                                          │
│ [APPROVE] [REJECT] [REQUEST CHANGES]    │
└──────────────────────────────────────────┘
```

### 4. Generate Complete Projects

Describe what you want, get a working codebase:

```
User: "Create a FastAPI blog with user auth, markdown posts, and SQLite"

AI generates:
├── app/
│   ├── models/user.py
│   ├── models/post.py
│   ├── auth/jwt.py
│   ├── routes/posts.py
│   ├── routes/auth.py
│   ├── templates/
│   └── static/
├── tests/
├── requirements.txt
├── README.md
└── docker-compose.yml (optional)

Everything is fully functional, tested, and documented.
```

### 5. Switch Models on the Fly

Open **Diagnostics → Model Configuration**:

| Role | Current Model | Actions |
|------|--------------|---------|
| Supervisor | qwen2.5-coder:3b | [Change] |
| Coder | qwen2.5-coder:3b | [Change] |
| Reviewer | qwen2.5-coder:3b | [Change] |
| Validator | qwen2.5-coder:3b | [Change] |
| Embeddings | nomic-embed-text | [Change] |

*Changes take effect immediately - no restart needed.*

### 6. Export Your Work

When ready to share or deploy:

1. Navigate to **Workspace** → **Export**
2. Choose format: ZIP / Directory
3. Select contents:
   - ☑ Source code
   - ☑ Documentation (README, API docs, user guide)
   - ☑ Architecture diagrams
   - ☑ Test suite
   - ☑ Deployment configs
4. Download complete package

---

## 🔧 Configuration Reference

### Environment Variables (`backend/.env`)

```env
# ============================================
# OLLAMA CONFIGURATION
# ============================================
OLLAMA_BASE_URL=http://localhost:11434

# ============================================
# MODEL ASSIGNMENT
# Each role can use a different model/provider
# ============================================
SUPERVISOR_MODEL=qwen2.5-coder:3b
CHAT_MODEL=qwen2.5-coder:3b
CODER_MODEL=qwen2.5-coder:3b
REVIEWER_MODEL=qwen2.5-coder:3b
VALIDATOR_MODEL=qwen2.5-coder:3b
EMBEDDING_MODEL=nomic-embed-text

# ============================================
# PROVIDER CONFIGURATION
# Future: openai, anthropic, gemini, openrouter
# ============================================
DEFAULT_PROVIDER=ollama
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=...
# GEMINI_API_KEY=...

# ============================================
# STORAGE PATHS
# ============================================
DATABASE_URL=sqlite:///./data/ai_factory.db
PROJECTS_ROOT=./data/projects
WORKSPACES_ROOT=./data/workspaces
INDEXES_ROOT=./data/indexes
CACHE_ROOT=./data/cache
ARTIFACTS_ROOT=./data/artifacts

# ============================================
# AGENT BEHAVIOR
# ============================================
MAX_AGENT_ITERATIONS=3
VALIDATION_ATTEMPTS=2
CACHE_TTL_SECONDS=3600
MAX_CONTEXT_TOKENS=8000

# ============================================
# LOGGING
# ============================================
LOG_LEVEL=INFO
LOG_FILE=./logs/ai_factory.log

# ============================================
# CORS & SECURITY
# ============================================
FRONTEND_URL=http://localhost:3000
ALLOWED_ORIGINS=["http://localhost:3000"]
```

---

## 📊 Diagnostics Dashboard

Monitor everything in real-time:

### System Health
```
┌─────────────────────────────────────────┐
│ SYSTEM HEALTH                           │
├─────────────────────────────────────────┤
│ Backend:     🟢 ONLINE (0.23s latency) │
│ Ollama:      🟢 CONNECTED              │
│ Database:    🟢 HEALTHY (45ms)         │
│ Cache:       🟢 ACTIVE (87% hit rate)  │
│ Vector Store:🟢 LOADED (1,234 vectors) │
└─────────────────────────────────────────┘
```

### Resource Usage
```
┌─────────────────────────────────────────┐
│ RESOURCE MONITOR                        │
├─────────────────────────────────────────┤
│ CPU:    ████░░░░░░ 38% (2.4/8 cores)   │
│ RAM:    ██████░░░░ 62% (4.9/8 GB)      │
│ GPU:    ████░░░░░░ 41% (if available)  │
│ Disk:   ██░░░░░░░░ 18% (18/100 GB)     │
└─────────────────────────────────────────┘
```

### Agent Performance
```
┌─────────────────────────────────────────┐
│ AGENT METRICS (Last 10 runs)           │
├─────────────────────────────────────────┤
│ Supervisor:  ████████░░ 0.45s avg      │
│ Context:     ██████░░░░ 0.89s avg      │
│ Coder:       ██████████ 2.34s avg      │
│ Validator:   ████░░░░░░ 0.23s avg      │
│ Reviewer:    ██████░░░░ 0.67s avg      │
└─────────────────────────────────────────┘
```

---

## 🏗️ Architecture Deep Dive

### Multi-Agent Workflow

```
User Input
    │
    ▼
┌──────────────┐
│  SUPERVISOR  │ ← Intent detection, planning, routing
│    Agent     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   CONTEXT    │ ← Retrieval, memory, context compression
│    Agent     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│    CODER     │ ← Generation, modification, refactoring
│    Agent     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  VALIDATOR   │ ← Syntax, import, type, lint checking
│    Agent     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   REVIEWER   │ ← Quality control, approval decision
│    Agent     │
└──────┬───────┘
       │
       ▼
   [APPROVED?]
       │
   Yes │   No
       │    │
       ▼    ▼
   Apply   Back to
   Changes  Coder
```

### Component Architecture

```yaml
Backend Components:
  API Layer:
    - FastAPI endpoints (REST + WebSocket)
    - Request validation (Pydantic)
    - Response streaming
    
  Agent System:
    - LangGraph workflow engine
    - 5 specialized agents
    - Tool calling interface
    
  Storage Layer:
    - SQLite (metadata, memory)
    - File system (projects, workspaces)
    - Vector index (semantic search)
    - Cache store (Redis-compatible)
    
  Processing Pipeline:
    - AST parsing (multiple languages)
    - Dependency analysis
    - Code-aware chunking
    - Incremental indexing
    
  Safety Systems:
    - Workspace isolation
    - Human approval workflow
    - Rollback capabilities
    - Version snapshots

Frontend Components:
  - Next.js 14 App Router
  - Real-time updates (WebSocket)
  - Monaco code editor
  - Diff viewer
  - Interactive chat
  - Live diagnostics
```

---

## 🛠️ Development Guide

### Running Tests

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm test

# End-to-end tests
npm run test:e2e
```

### Code Quality

```bash
# Backend
black app/ tests/
isort app/ tests/
mypy app/
ruff check app/

# Frontend
npm run lint
npm run type-check
```

### Adding a New Provider

1. Create provider class in `backend/app/config/providers/`
2. Implement required interface
3. Register in `ProviderFactory`
4. Update `.env` with provider-specific variables

```python
# Example: Adding OpenAI support
class OpenAIProvider(BaseProvider):
    def get_llm(self, model_name: str):
        return ChatOpenAI(
            model=model_name,
            api_key=os.getenv("OPENAI_API_KEY")
        )
```

### Adding a New Tool

1. Define tool schema in `backend/app/tools/schemas.py`
2. Implement tool logic
3. Register tool with agent

```python
@tool
def custom_tool(param: str) -> ToolResult:
    """Tool description for LLM"""
    # Implementation
    return ToolResult(...)
```

---

## 🐛 Troubleshooting Guide

### Issue: Ollama connection refused

**Symptoms:** Backend log shows `ConnectionError to Ollama`

**Solutions:**
```bash
# Check if Ollama is running
ollama list

# Restart Ollama
ollama serve

# Verify URL (default: http://localhost:11434)
curl http://localhost:11434/api/tags

# If using custom port, update .env
OLLAMA_BASE_URL=http://localhost:11435
```

### Issue: Model not found

**Symptoms:** `Model 'xxx' not found` error

**Solutions:**
```bash
# List available models
ollama list

# Pull missing model
ollama pull qwen2.5-coder:3b

# Verify model exists
ollama run qwen2.5-coder:3b "test"
```

### Issue: Out of memory

**Symptoms:** Process killed, slow responses

**Solutions:**
```bash
# Use smaller model
SUPERVISOR_MODEL=qwen2.5-coder:1.5b

# Reduce context size
MAX_CONTEXT_TOKENS=4000

# Enable aggressive caching
CACHE_TTL_SECONDS=7200

# Or upgrade to 3B model with more RAM
```

### Issue: Indexing stuck

**Symptoms:** Project analysis never completes

**Solutions:**
```bash
# Clear cache and retry
rm -rf data/cache/*
rm -rf data/indexes/*

# Check for corrupted files
python -m app.diagnostics check-index

# Rebuild index
python -m app.indexing rebuild --project-id=<id>
```

### Issue: Workspace permission denied

**Symptoms:** Cannot write to workspace

**Solutions:**
```bash
# Fix permissions
chmod -R 755 data/workspaces/

# Check disk space
df -h

# Clear old workspaces
python -m app.workspace cleanup --days=7
```

---

## 📈 Performance Tuning

### For Fastest Responses (3-5 seconds)

```env
# Use smallest capable model
SUPERVISOR_MODEL=qwen2.5-coder:1.5b
CODER_MODEL=qwen2.5-coder:1.5b
MAX_CONTEXT_TOKENS=2000

# Aggressive caching
CACHE_TTL_SECONDS=86400

# Minimal retrieval
RETRIEVAL_LIMIT=5
```

### For Best Quality (10-20 seconds)

```env
# Use larger model
CODER_MODEL=llama2:7b
MAX_CONTEXT_TOKENS=8000

# Thorough retrieval
RETRIEVAL_LIMIT=20

# Deep validation
VALIDATION_ATTEMPTS=3
```

### Memory-Constrained Systems (<8GB RAM)

```env
# Use CPU-optimized models
SUPERVISOR_MODEL=qwen2.5-coder:1.5b

# Limit concurrent operations
MAX_CONCURRENT_AGENTS=1

# Smaller batch sizes
INDEXING_BATCH_SIZE=50
```

---

## 🔐 Security Best Practices

1. **Never commit `.env`** - Already in `.gitignore`
2. **Use environment-specific configs** - `.env.production`, `.env.development`
3. **Regular workspace cleanup** - Automatically removes old workspaces
4. **Review before applying** - Human approval required by default
5. **Audit logs enabled** - All agent actions logged
6. **API keys stored securely** - Using system keychain (optional)

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Development workflow
- Code standards
- Pull request process
- Architecture decisions

---

## 📄 License

Proprietary - All rights reserved

---

## 🆘 Support & Resources

- **Documentation**: `/docs` directory
- **API Reference**: http://localhost:8000/docs
- **Issue Tracker**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Examples**: `/examples` directory

---

## 🎯 Example Use Cases

### 1. Legacy Code Modernization
```
User: "Convert this Django 1.11 code to Django 4.2"
AI: Analyzes 50+ files, generates migration plan, implements changes
Result: Modern, working codebase with tests
```

### 2. Performance Optimization
```
User: "Find and fix N+1 queries in this GraphQL resolver"
AI: Profiles queries, identifies bottlenecks, rewrites resolvers
Result: 90% reduction in database queries
```

### 3. Feature Addition
```
User: "Add two-factor authentication to the login flow"
AI: Modifies auth service, adds TOTP, updates UI, writes tests
Result: Fully functional 2FA with SMS backup
```

### 4. Bug Investigation
```
User: "Users are getting 500 errors randomly, help debug"
AI: Analyzes logs, traces execution, identifies race condition
Result: Fix with explanation and tests
```

---

## 🚀 Roadmap

### ✅ Phase 1 (Current)
- Core multi-agent system
- Local LLM (Ollama)
- Workspace isolation
- Human approval workflow
- Basic vector search
- Project import/export

### 🔄 Phase 2 (In Progress)
- Knowledge graph (Neo4j)
- Multi-file coordinated edits
- Custom fine-tuning
- VSCode extension
- CI/CD integration

### 📅 Phase 3 (Planned)
- Distributed execution
- Real-time collaboration
- Cloud provider support
- Marketplace for agents
- Enterprise features

---

## 🙏 Acknowledgments

- LangChain/LangGraph team
- Ollama team for local LLMs
- FastAPI community
- Next.js team

---

**Built for professional engineers. Runs on your hardware. You own your data.**

<div align="center">
  <sub>Questions? Issues? Ideas? Open a GitHub discussion.</sub>
</div>