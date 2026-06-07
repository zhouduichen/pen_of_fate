# Pen of Fate / 缘之笔

AI-assisted Galgame creation platform. Writers bring their stories; the AI analyzes and structures them into characters, scenes, and branching scripts. Then add visual assets, playtest, and export a playable visual novel — no coding required.

> **Tech Stack:** React 18 + TypeScript + Vite 5 + Ant Design 5 · FastAPI + SQLAlchemy + SQLite · Tauri 2 (desktop shell)

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
python run_backend.py
```

Starts the API on `http://127.0.0.1:8765`. A demo project is auto-created on first run.

### Frontend (dev mode)

```bash
cd frontend
npm install
npm run dev
```

Opens at `http://localhost:5173`. The Vite dev server proxies `/api` requests to the backend.

### Desktop app (Tauri)

```bash
cd frontend
npm install
npm run tauri dev
```

Requires Rust + Tauri CLI. The Rust shell spawns the Python backend automatically.

## Project Structure

```
pen-of-fate/
├── frontend/               # React + Vite + Tauri
│   ├── src/
│   │   ├── api/            # API client (Axios)
│   │   ├── components/     # Shared components (AppLayout)
│   │   ├── pages/          # Route pages (6 workflow steps)
│   │   ├── stores/         # Zustand stores
│   │   ├── types/          # TypeScript interfaces
│   │   ├── theme.ts        # Design tokens (DESIGN.md)
│   │   ├── main.tsx        # Entry point
│   │   └── index.css       # CSS variables + utilities
│   └── src-tauri/          # Tauri 2 Rust shell
├── backend/
│   ├── pen_of_fate_core/   # FastAPI application
│   │   ├── routers/        # API route handlers
│   │   ├── services/       # Business logic
│   │   ├── adapters/       # AI provider adapters
│   │   ├── mock_data/      # Demo project data
│   │   ├── models.py       # SQLAlchemy models
│   │   ├── schemas.py      # Pydantic schemas
│   │   └── database.py     # SQLite connection
│   └── scripts/            # Utility scripts
├── scripts/                # Build/package scripts
├── DESIGN.md               # Visual design system
└── PRODUCT.md              # Product strategy
```

## 5-Step Workflow

| Step | Page | Description |
|------|------|-------------|
| 1 | ImportAnalysis | Paste or upload story text; AI extracts structure |
| 2 | CoreConfirm | Review and approve AI-generated candidates |
| 3 | AssetProcessing | Upload backgrounds, sprites, BGM |
| 4 | PlaytestEdit | Preview the VN, edit dialogue in context |
| 5 | ExportPublish | Export Web or Ren'Py package |

## AI Configuration

By default, the app uses built-in mock data. To use a real LLM:

1. Go to **AI 设置** (sidebar bottom)
2. Select a provider (OpenAI / Custom)
3. Enter API Key and model name
4. Save — subsequent imports will use the configured model

## Building for Distribution

```bash
# Build frontend
cd frontend && npm run build

# Build backend executable
python scripts/build_backend_exe.py

# Prepare embedded Python for Tauri
python scripts/prepare_embed.py

# Build Tauri desktop app
cd frontend && npx tauri build
```

## Design System

The UI follows the **"Glass Atelier"** design system (see `DESIGN.md`):
- Rose quartz palette with pink `#f06292` primary
- Frosted glass surfaces with `backdrop-filter: blur()`
- Warm pink-tinted shadows (never cool gray)
- Pill-shaped buttons (24px radius)
- Chinese-first typography (`Microsoft YaHei`)

## License

MIT
