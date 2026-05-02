# The Brew House Local-First Chatbot

Chatbot tu van F&B cho The Brew House theo huong `C-lite`:

- `structured data` la source of truth
- `local retrieval` mac dinh de app chay chac ngay tren may local
- `Ollama` chi la lop optional de dien dat cau tra loi tu nhien hon
- `deterministic fallback` dam bao app van chay khi khong co local LLM

## Kien truc

### Ingest phase
- Doc du lieu goc tu `data/raw/store.json`
- Normalize thanh du lieu co cau truc va retrieval documents
- Build retrieval store local vao `data/processed/retrieval_documents.json`
- Ghi manifest de debug version du lieu

### Runtime startup phase
- Tai config
- Dam bao processed data va retrieval store da san sang
- Kiem tra optional Ollama health
- Khoi dong FastAPI

### Runtime request phase
- Classify intent bang heuristics de debug ro rang
- Structured lookup cho gia, gio mo cua, wifi, payment, refund, booking
- Retrieval cho FAQ va recommendation context
- Neu Ollama san sang thi rewrite cau tra loi dua tren evidence
- Neu Ollama loi hoac tat thi tra ve deterministic answer

## Cau truc thu muc

```text
data/
  raw/
  processed/
scripts/
src/the_brew_house_bot/
  api/
  core/
  data/
  ingest/
  llm/
  retrieval/
  schemas/
  services/
storage/chroma/
tests/
```

## Chay local

### 1. Cai dependency

```bash
pip install -e .[dev]
```

### 2. Build data va retrieval store

```bash
python scripts/ingest.py
```

### 3. Chay API

```bash
uvicorn the_brew_house_bot.api.app:app --reload
```

### 4. Test nhanh

```bash
curl -X POST http://127.0.0.1:8000/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Quan co wifi va cho ngoi lam viec khong?\"}"
```

## Ollama la optional

Mac dinh app van tra loi duoc neu khong co Ollama.

Neu muon bat local LLM:

1. Cai va chay Ollama local
2. Pull mot model nho, vi du `qwen3:4b`
3. Dat bien moi truong neu can:

```bash
set OLLAMA_ENABLED=true
set OLLAMA_MODEL=qwen3:4b
```

Neu Ollama khong san sang, app se tu dong fallback ve deterministic mode.

## Nang cap semantic retrieval sau

Ban co the nang cap len `Chroma + sentence-transformers` sau khi can semantic retrieval manh hon:

```bash
pip install .[semantic]
```

Ban scaffold hien tai van giu kien truc de nang cap duong nay, nhung mac dinh uu tien ban demo local nhe va de debug.

## Goi y debug

- Kiem tra `/health` de xem data, index va Ollama co san sang khong
- Moi response tra ve `trace` de thay intent, entities, docs duoc retrieve va ly do fallback
- Thay doi du lieu F&B trong `data/raw/store.json`, sau do chay lai `python scripts/ingest.py`
