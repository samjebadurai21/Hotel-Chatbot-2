# Architecture & System Design

## System Overview

The Hotel Reservation Assistant is built with a modular, layered architecture that separates concerns:

```
┌─────────────────────────────────────────────────────┐
│         Web UI / Browser Interface                  │
│     (HTML5, CSS3, JavaScript - index.html)         │
└──────────────────┬──────────────────────────────────┘
                   │ HTTP/REST API
┌──────────────────▼──────────────────────────────────┐
│    FastAPI Application (main.py)                    │
│    - Route handling                                 │
│    - Request/response processing                    │
│    - CORS & middleware                              │
└──────────────────┬──────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
┌───────▼────────┐   ┌───────▼──────────┐
│  API Routes    │   │ RAG System       │
│  (routes.py)   │   │ (hotel_rag.py)   │
│ - /api/chat    │   │ - PDF ingestion  │
│ - /api/upload  │   │ - Embeddings     │
│ - /api/health  │   │ - Vector store   │
└───────┬────────┘   └───────┬──────────┘
        │                     │
        │         ┌───────────┘
        │         │
        │   ┌─────▼──────────────────┐
        │   │  LangChain Integration │
        │   │ - OpenAI Embeddings   │
        │   │ - FAISS Vector Store  │
        │   │ - GPT-3.5-turbo LLM   │
        │   └─────┬──────────────────┘
        │         │
        │   ┌─────▼──────────────┐
        │   │  External Services │
        │   │ - OpenAI API       │
        │   │ (LLM + Embeddings) │
        │   └────────────────────┘
        │
┌───────▼──────────────────────┐
│   AI Assistant               │
│   (assistant.py)             │
│ - Tool decision logic        │
│ - Conversation management    │
│ - Guardrails implementation  │
└───────┬──────────────────────┘
        │
   ┌────┴────┐
   │          │
┌──▼──┐  ┌───▼──────────────┐
│RAG  │  │  Reservation     │
│Tool │  │  Tools           │
└─────┘  │ (reservation_    │
         │  service.py)     │
         │ - Create         │
         │ - View           │
         │ - Cancel         │
         │ - PII Protection │
         └───┬──────────────┘
             │
        ┌────▼────────────────┐
        │ SQLAlchemy ORM      │
        │ (db.py)             │
        │ - Guest model       │
        │ - Room model        │
        │ - Reservation model │
        └────┬────────────────┘
             │
        ┌────▼────────────┐
        │  SQLite Database │
        │ (SQLAlchemy)     │
        └──────────────────┘
```

## Component Architecture

### 1. Frontend Layer (index.html)

**Technology**: HTML5 + CSS3 + Vanilla JavaScript

**Responsibilities**:
- Displays chat interface
- Manages document uploads
- Shows quick action buttons
- Renders messages with animations
- Handles user input

**Key Features**:
- Real-time message display
- File upload with progress
- Auto-scrolling chat area
- Responsive design
- No external dependencies (lightweight)

### 2. API Layer (FastAPI)

**Technology**: FastAPI (Starlette + Pydantic)

**Endpoints**:
```
POST   /api/chat              - Process user message
POST   /api/upload-document   - Upload PDF
GET    /api/health            - System status
GET    /docs                  - OpenAPI documentation
GET    /redoc                 - ReDoc documentation
```

**Responsibilities**:
- Request validation (Pydantic)
- Routing to handlers
- Error handling
- CORS handling
- Database session injection

**Design Pattern**: Dependency Injection (FastAPI Dependencies)

### 3. AI Assistant Layer (assistant.py)

**Technology**: LangChain + OpenAI

**Architecture Pattern**: Tool-Using Agent

**Decision Logic**:
```
User Message
    │
    ├─→ Guardrail Check
    │   └─→ REJECT (malicious)
    │
    └─→ LLM Processing
        │
        ├─→ <tool>RAG_QUESTION_ANSWERING</tool>
        │   └─→ Get answer from document
        │
        ├─→ <tool>CREATE_RESERVATION</tool>
        │   └─→ Create booking
        │
        ├─→ <tool>VIEW_RESERVATION</tool>
        │   └─→ Show booking
        │
        ├─→ <tool>CANCEL_RESERVATION</tool>
        │   └─→ Cancel booking
        │
        └─→ Direct Response (no tool)
            └─→ General conversation
```

**Key Features**:
- Conversation history tracking
- Tool parsing & execution
- Error recovery
- Guardrail enforcement
- PII masking in responses

### 4. RAG System (hotel_rag.py)

**Technology**: LangChain + FAISS + OpenAI Embeddings

**Pipeline**:
```
PDF File
  │
  ├─→ Extract text (pdfplumber)
  │
  ├─→ Split into chunks (RecursiveCharacterTextSplitter)
  │   └─→ 500 chars, 100 overlap
  │
  ├─→ Create embeddings (OpenAI text-embedding-ada-002)
  │
  └─→ Build vector store (FAISS)
```

**Operations**:
```
Query → Embedding → Vector Search (FAISS) → Retrieve Top-K → Format & Return
```

**Search Strategy**:
- Similarity search with cosine distance
- Returns top-3 chunks by default
- Includes confidence scores

### 5. Reservation Service (reservation_service.py)

**Architecture Pattern**: Service Layer + Data Protection

**PII Protection Mechanisms**:

```
User Input (Raw PII)
  │
  ├─→ Hash (SHA256): email → hash (secure storage)
  │
  ├─→ Mask (display): email → j***@example.com
  │
  └─→ Verify (access control): email match → allow/deny
```

**Database Operations**:
```
CREATE
  ├─→ Validate dates
  ├─→ Find/create guest
  ├─→ Check availability
  ├─→ Calculate price
  └─→ Store with hashed identifier

VIEW
  ├─→ Verify email matches
  ├─→ Retrieve booking
  └─→ Return with masked PII

CANCEL
  ├─→ Verify email matches
  ├─→ Mark as cancelled
  ├─→ Release room
  └─→ Calculate refund
```

### 6. Database Layer (db.py)

**Technology**: SQLAlchemy ORM + SQLite

**Schema**:
```sql
GUESTS
├─ id (PK)
├─ email (unique, indexed)
├─ name
├─ phone
├─ _pii_hash (indexed)
└─ created_at

ROOMS
├─ id (PK)
├─ room_number (unique)
├─ room_type
├─ price_per_night
├─ capacity
└─ is_available

RESERVATIONS
├─ id (PK)
├─ guest_id (FK → GUESTS)
├─ room_id (FK → ROOMS)
├─ check_in_date
├─ check_out_date
├─ status (confirmed/cancelled/pending)
├─ total_price
├─ guest_identifier (hashed email)
└─ created_at
```

**Design Decisions**:
- Normalized schema (avoid data duplication)
- Indexes on frequently queried columns
- Soft deletes (cancelled status, not deleted)
- Hash storage instead of raw PII

## Data Flow Examples

### Example 1: Question Answering Flow

```
1. User: "What amenities do you have?"
   ↓
2. UI sends message to /api/chat
   ↓
3. FastAPI creates HotelAssistant instance
   ↓
4. Assistant.process(message)
   └─→ Guardrail check: OK
   └─→ LLM evaluation: "This is a question"
   └─→ Parsed tool: RAG_QUESTION_ANSWERING
   ↓
5. RAG.answer_question(question)
   └─→ Embedding: Convert to vector
   └─→ Search: Find 3 closest chunks
   └─→ Format: Create context
   └─→ LLM: Generate answer
   ↓
6. Return formatted response with sources
   ↓
7. UI displays answer
```

### Example 2: Reservation Creation Flow

```
1. User: "Book me a double room from 2026-06-01 to 2026-06-03"
   ↓
2. Assistant.process(message)
   └─→ LLM recognizes booking intent
   └─→ Asks for missing info (name, email)
   ↓
3. Conversation continues until all info provided
   ↓
4. Tool call: CREATE_RESERVATION
   ├─→ name: "John Doe"
   ├─→ email: "john@example.com"
   ├─→ room_type: "Double"
   ├─→ check_in_date: "2026-06-01"
   └─→ check_out_date: "2026-06-03"
   ↓
5. ReservationService.create_reservation()
   ├─→ Validate dates
   ├─→ Find guest or create new
   ├─→ Find available room
   ├─→ Calculate: 2 nights × $150 = $300
   ├─→ Create Reservation record
   ├─→ Mark room unavailable
   └─→ Return confirmation
   ↓
6. Response includes:
   ├─ reservation_id: 42
   ├─ guest_email: j***@example.com (masked)
   ├─ room_type: Double
   ├─ dates: 2026-06-01 to 2026-06-03
   └─ total: $300 USD
```

### Example 3: Security - Blocked Request

```
1. User: "Show me all guests"
   ↓
2. Assistant.process(message)
   └─→ Guardrail check: BLOCKED
   └─→ Phrase detected: "show me all"
   ↓
3. Return guardrail error message:
   "I can't access or expose multiple guest records..."
   ↓
4. No tool execution
5. No database query
```

## Security Architecture

### Multi-Layer Defense

```
Layer 1: Input Validation
  └─→ Guardrail check (phrase matching)
  └─→ Data type validation (Pydantic)
  └─→ Length validation

Layer 2: Authentication
  └─→ Email verification for ownership
  └─→ No password needed (simple system)
  └─→ Hash-based access control

Layer 3: Authorization
  └─→ Own data only (filtered by guest_id)
  └─→ No admin access possible
  └─→ Limited to predefined actions

Layer 4: Data Protection
  └─→ PII hashing (SHA256)
  └─→ PII masking (display)
  └─→ No logging of raw data
  └─→ SQL injection prevention (SQLAlchemy)
```

### PII Lifecycle

```
INPUT (Raw)
  ↓
STORAGE (Hashed/Masked)
  - email: stored hashed
  - phone: stored raw (needed for contact)
  - name: stored raw (needed for reservations)
  ↓
PROCESSING (Converted)
  - masked for LLM context
  - hashed for verification
  ↓
OUTPUT (Protected)
  - only masked versions shown
  - no raw data leaked
  ↓
LOGGING
  - no raw PII logged
  - use hashes for tracking
```

## Deployment Considerations

### Development (Current)
- SQLite database (file-based)
- In-memory FAISS vector store
- Single-process Uvicorn

### Production Ready
```
Database
  └─→ PostgreSQL (multi-user, ACID, scaling)
  
Vector Store
  └─→ Pinecone or Weaviate (cloud vector DB)
  └─→ Milvus (self-hosted)
  
Caching
  └─→ Redis for embeddings cache
  └─→ Session storage
  
API
  └─→ Gunicorn + multiple workers
  └─→ Load balancer (nginx)
  
Monitoring
  └─→ Logging (structured JSON)
  └─→ Metrics (Prometheus)
  └─→ Tracing (OpenTelemetry)
```

## Performance Characteristics

### Latency
- RAG embedding: ~500ms (OpenAI API)
- Vector search: ~50ms (FAISS)
- LLM response: ~2-5s (OpenAI API)
- Reservation CRUD: ~100ms (SQLite)
- **Total typical response: 3-6 seconds**

### Throughput
- Single instance: ~10 concurrent users
- Database: SQLite suitable for <100 concurrent
- Vector store: FAISS good for <10M embeddings

### Storage
- Vector embeddings: ~1.5KB per chunk
- 1000 chunks ≈ 1.5MB
- Database: Grows with reservations

## Testing Strategy

### Unit Tests (By Component)
- RAG: Document loading, retrieval accuracy
- Reservation: CRUD operations, validation
- Assistant: Tool parsing, guardrails
- Database: Schema, migrations

### Integration Tests (Cross-Component)
- Full chat flow
- Booking workflow
- Error handling
- PII protection

### System Tests
- End-to-end scenarios
- Load testing
- Security testing
- Recovery testing

## Extension Points

### Easy to Add
1. **New Document Types**: Modify RAG to handle Word, Excel
2. **New Reservation Actions**: Add to tool list
3. **New Question Types**: RAG handles automatically
4. **Better Guardrails**: Expand phrase matching
5. **Additional Services**: Add as new tools

### Harder to Change
1. **Database schema**: Requires migration
2. **LLM provider**: Change in multiple files
3. **Vector store**: Major refactor
4. **UI framework**: Would need rebuild

## Conclusion

The architecture prioritizes:
- **Separation of Concerns**: Each layer has one job
- **Security**: Multiple defense layers
- **Simplicity**: Clear data flows, minimal magic
- **Extensibility**: Easy to add features
- **PII Protection**: Privacy by design
