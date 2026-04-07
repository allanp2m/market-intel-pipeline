# Tasks — Market Intel Pipeline

## Feature 1: Streaming Chat (SSE)
- [x] 1.1 Criar endpoint `POST /api/v1/chat/stream` com Server-Sent Events
- [x] 1.2 Adaptar `BaseAgent.answer()` para suportar streaming via OpenAI stream=True
- [x] 1.3 Manter endpoint `/chat` síncrono existente (backward compatible)
- [x] 1.4 Testar streaming com curl e documentar no README

## Feature 2: Dashboard Streamlit
- [x] 2.1 Criar `dashboard/app.py` com layout principal (sidebar + páginas)
- [x] 2.2 Página "News" — listar notícias com filtro por categoria
- [x] 2.3 Página "Insights" — exibir insights gerados com cards
- [x] 2.4 Página "Chat" — interface de chat com seleção de agente
- [x] 2.5 Adicionar container Streamlit no docker-compose
- [x] 2.6 Conectar chat ao endpoint streaming (SSE)

## Feature 3: Mais Fontes de Dados
- [x] 3.1 Integrar Yahoo Finance (yfinance) — cotações e dados de mercado
- [x] 3.2 Integrar RSS feeds (Reuters, Bloomberg) como fonte alternativa
- [x] 3.3 Criar `SourceRegistry` para gerenciar múltiplas fontes
- [x] 3.4 Atualizar bronze flow para ingerir de todas as fontes
- [x] 3.5 Adicionar dados de mercado (preços, variações) ao contexto dos agentes

## Feature 4: Testes de Integração
- [x] 4.1 Configurar testcontainers com PostgreSQL + pgvector
- [x] 4.2 Teste de integração: pipeline bronze → silver → gold
- [x] 4.3 Teste de integração: endpoint /chat com banco real
- [x] 4.4 Teste de integração: endpoint /news com dados persistidos
- [x] 4.5 Adicionar fixtures compartilhadas em conftest.py
