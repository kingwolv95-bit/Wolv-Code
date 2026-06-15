# Project Summary — AI Software Factory (Phase 1)

This repository contains a Phase 1 implementation of a local-first AI Software Factory platform.

Implemented features (Phase 1):

- FastAPI backend with endpoints for chat, indexing, workspace management, workflows, diagnostics, and model configuration.
- Core agents: Supervisor, Context, Coder, Validator, Reviewer.
- Embedding factory with local TF-IDF fallback and remote adapter support (Nomic example).
- Hybrid retrieval combining semantic and keyword search.
- Workspace manager with snapshot, apply, rollback features.
- Memory store and run logging via SQLite.
- Exporter for packaging approved workspaces.
- Incremental project scanner and indexer.
- Basic Next.js frontend shell.
- Tests covering tools and workflow.

Limitations & next steps (Phase 2):

- Full frontend features: diff viewer, code editor, approval UI.
- Deeper repository health scoring and insights.
- Advanced knowledge graph features and migration to Neo4j.
- Expanded provider integrations (OpenAI, Anthropic, Gemini).
- Authentication and access control.
# Project Summary

Phase 1 delivers a modular backend (FastAPI) and a minimal Next.js frontend. Core subsystems implemented:

- Provider and model factories
- Workspace manager with isolated workspaces and snapshotting
- Incremental project scanner
- TF-IDF embedding fallback and hybrid retrieval hook
- Simple AST-based parser for Python
- Supervisor, Context, Coder, Validator, Reviewer agents with tool integration
- Diagnostics and basic chat proxy to local Ollama endpoints
