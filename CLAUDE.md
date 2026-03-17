# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Docker-based local development environment for Neo4j 5.18. No build step; purely configuration and container orchestration.

## Commands

```bash
# Start all services
docker compose up -d

# Tail logs
docker compose logs -f

# Stop services
docker compose down

# Full reset (destroys all volumes/data)
docker compose down -v
```

## Architecture

| Service | Port(s) | Protocol | Credentials |
|---------|---------|----------|-------------|
| Neo4j | 7474 (HTTP), 7687 (Bolt) | HTTP / Bolt | neo4j / password123 |

**Neo4j** — property graph DB with Cypher query language. APOC plugin enabled. Browser UI at `http://localhost:7474`.

### Configuration files

- `docker-compose.yml` — Neo4j service; defines volumes and health checks
