# Qdrant Vector Database Setup Guide

This guide explains how to set up and use Qdrant for the AI-powered maintenance Q&A system.

## 📋 Overview

Qdrant is used to store maintenance procedure documents as vector embeddings, enabling:
- **Semantic search** - Find relevant procedures based on meaning, not keywords
- **RAG (Retrieval Augmented Generation)** - AI assistant provides accurate, grounded answers
- **Scalability** - Handle thousands of maintenance documents
- **Persistence** - Data survives container restarts

---

## 🚀 Quick Start

### 1. Start Qdrant Container

```bash
# Start all services including Qdrant
docker-compose up -d

# Verify Qdrant is running
docker ps | grep qdrant

# Check Qdrant health
curl http://localhost:6333/healthz
```

### 2. Set OpenAI API Key

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
nano .env
```

Add:
```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Populate Qdrant with Maintenance Knowledge

```bash
# Install dependencies
pip install -e .

# Run population script
python populate_qdrant.py
```

Expected output:
```
======================================================================
POPULATING QDRANT VECTOR DATABASE
======================================================================

1️⃣ Connecting to Qdrant at http://localhost:6333...
✅ Connected to Qdrant!

2️⃣ Creating collection 'maintenance_knowledge'...
✅ Collection created!

3️⃣ Generating embeddings and uploading documents...
   📄 Processing: bearing_failure
   📄 Processing: overheating
   📄 Processing: imbalance
   📄 Processing: electrical_fault
   📄 Processing: general_degradation
   📄 Processing: preventive_maintenance
✅ Uploaded 6 documents to Qdrant!

4️⃣ Verifying...
✅ Collection info:
   - Vectors count: 6
   - Points count: 6

======================================================================
✅ QDRANT POPULATION COMPLETE!
======================================================================
```

---

## 🔧 Configure n8n Workflows

### 1. Add Qdrant Credentials in n8n

1. Open n8n: http://localhost:5678
2. Go to **Settings → Credentials**
3. Click **Add Credential**
4. Select **Qdrant API**
5. Configure:
   - **Name**: "Qdrant account"
   - **URL**: `http://qdrant:6333` (from within Docker) or `http://localhost:6333` (from host)
   - **API Key**: Leave empty (no authentication in development)

### 2. Import AI Agent Workflows

1. In n8n, go to **Workflows**
2. Click **Import from File**
3. Import these workflows:
   - `config/n8n/workflow_ai_agent_analysis.json`
   - `config/n8n/workflow_ai_agent_qa.json`

### 3. Verify Connections

The workflows should now have all nodes properly connected:

**AI Agent Analysis Workflow:**
```
OpenAI Embeddings → Qdrant Vector Store → Vector Store Retriever → Q&A Chain
```

**AI Agent Q&A Workflow:**
```
Webhook → Get Equipment Data → AI Agent (with Qdrant context) → Response
```

---

## 🧪 Testing

### Test 1: Verify Qdrant Collection

```bash
# Check collection exists
curl http://localhost:6333/collections/maintenance_knowledge

# Query a document
curl -X POST http://localhost:6333/collections/maintenance_knowledge/points/scroll \
  -H "Content-Type: application/json" \
  -d '{"limit": 1}'
```

### Test 2: Test Semantic Search

```python
from qdrant_client import QdrantClient
from openai import OpenAI
import os

# Connect
client = QdrantClient(url="http://localhost:6333")
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Search for bearing issues
query = "What to do when bearing is making noise?"
query_embedding = openai_client.embeddings.create(
    model="text-embedding-3-small",
    input=query
).data[0].embedding

results = client.search(
    collection_name="maintenance_knowledge",
    query_vector=query_embedding,
    limit=3
)

for result in results:
    print(f"Score: {result.score}")
    print(f"Key: {result.payload['key']}")
    print("-" * 50)
```

### Test 3: Test n8n AI Agent

```bash
# Test the Q&A webhook
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the steps to fix a bearing failure?",
    "equipment_id": "MOTOR-01"
  }'
```

Expected response includes detailed procedure from Qdrant knowledge base.

---

## 📚 Maintenance Knowledge Included

The system includes procedures for:

1. **Bearing Failure**
   - Symptoms, root causes, 8-step procedure
   - Tools: Bearing puller, hydraulic press, alignment tools
   - Time: 4-6 hours, Priority: P1

2. **Overheating**
   - Symptoms, root causes, 8-step procedure
   - Tools: Infrared thermometer, cleaning supplies
   - Time: 2-3 hours, Priority: P2

3. **Imbalance**
   - Symptoms, root causes, 8-step procedure
   - Tools: Vibration analyzer, balancing machine
   - Time: 3-5 hours, Priority: P2

4. **Electrical Fault**
   - Symptoms, root causes, 8-step procedure
   - Tools: Multimeter, megohmmeter, clamp meter
   - Time: 2-4 hours, Priority: P1

5. **General Degradation**
   - Symptoms, root causes, 8-step procedure
   - Tools: Standard tools, grease gun
   - Time: 1-2 hours, Priority: P3

6. **Preventive Maintenance**
   - Daily, weekly, monthly, quarterly, annual schedules
   - Best practices

---

## 🔄 Updating Knowledge Base

To add or update maintenance procedures:

1. Edit `populate_qdrant.py`
2. Add new entries to `MAINTENANCE_KNOWLEDGE` dictionary
3. Run the script again:

```bash
python populate_qdrant.py
```

The script will:
- Delete the existing collection
- Create a new collection
- Re-upload all documents with fresh embeddings

---

## 🐛 Troubleshooting

### Problem: "Failed to connect to Qdrant"

**Solution:**
```bash
# Check if Qdrant container is running
docker ps | grep qdrant

# If not running, start it
docker-compose up -d qdrant

# Check logs
docker logs satnusa_qdrant
```

### Problem: "OPENAI_API_KEY not set"

**Solution:**
```bash
# Add to .env file
echo 'OPENAI_API_KEY=sk-your-key-here' >> .env

# Or export temporarily
export OPENAI_API_KEY=sk-your-key-here
```

### Problem: "Collection already exists"

**Solution:**
The script automatically deletes and recreates the collection. If you see errors:

```bash
# Manually delete collection
curl -X DELETE http://localhost:6333/collections/maintenance_knowledge

# Run script again
python populate_qdrant.py
```

### Problem: n8n workflow shows "Qdrant not connected"

**Solution:**
1. Check Qdrant credentials in n8n are correct
2. Use `http://qdrant:6333` (Docker internal network)
3. Verify collection exists:
   ```bash
   curl http://localhost:6333/collections
   ```

---

## 📊 Monitoring

### Qdrant Web UI

Qdrant doesn't have a built-in UI, but you can use the REST API:

```bash
# Get collections
curl http://localhost:6333/collections

# Get collection details
curl http://localhost:6333/collections/maintenance_knowledge

# Get all points
curl -X POST http://localhost:6333/collections/maintenance_knowledge/points/scroll \
  -H "Content-Type: application/json" \
  -d '{"limit": 100}'
```

### Check Vector Count

```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
info = client.get_collection("maintenance_knowledge")
print(f"Vectors: {info.vectors_count}")
print(f"Points: {info.points_count}")
```

---

## 🎯 Integration with n8n Workflows

### Workflow 1: AI Agent Analysis
- Runs every 30 minutes
- Analyzes equipment issues
- Uses Qdrant to find relevant maintenance procedures
- Generates intelligent alerts

### Workflow 2: AI Agent Q&A
- Webhook-based interactive chatbot
- Answers questions about equipment
- Uses Qdrant for context-aware responses
- Maintains conversation history

---

## 💰 Cost Considerations

### OpenAI Embeddings
- **Model**: text-embedding-3-small
- **Cost**: ~$0.02 per 1M tokens
- **Initial load**: 6 documents ≈ 3,000 tokens ≈ $0.00006
- **Per query**: ~100 tokens ≈ $0.000002

### Qdrant Storage
- **Free** for self-hosted
- **Storage**: ~1 KB per document
- **RAM**: ~2 MB for 6 documents (including indexes)

**Total monthly cost** (100 queries/day): ~$0.01 📉

---

## 🔐 Security Notes

For production:

1. **Enable Qdrant authentication**:
   ```yaml
   # docker-compose.yml
   qdrant:
     environment:
       - QDRANT__SERVICE__API_KEY=your-secret-key
   ```

2. **Use HTTPS**:
   - Put Qdrant behind a reverse proxy (Nginx/Traefik)
   - Enable TLS

3. **Limit access**:
   - Use Docker networks
   - Firewall rules
   - VPN for remote access

# 📚 Qdrant Population Script - Gemini Embeddings

## Overview

This script populates the Qdrant vector database with maintenance knowledge using **Google Gemini embeddings** (`models/embedding-001`).

---

## ✅ What Changed

### Before (OpenAI):
- Used `openai` package
- `text-embedding-3-small` model
- 1536 dimensions
- Required `OPENAI_API_KEY`

### After (Gemini):
- Uses `langchain-google-genai` package (already installed)
- `models/embedding-001` model
- 768 dimensions
- Requires `GOOGLE_API_KEY`

---

## 🚀 Quick Start

### 1. Set Environment Variable

```bash
# Add to .env file
GOOGLE_API_KEY=your-google-api-key-here
```

Get your key from: https://aistudio.google.com/app/apikey

### 2. Make Sure Qdrant is Running

```bash
docker-compose up -d qdrant

# Verify
curl http://localhost:6333/
```

### 3. Run the Script

```bash
python extra/populate_qdrant.py
```

---

## 📊 Expected Output

```
======================================================================
POPULATING QDRANT VECTOR DATABASE
======================================================================

1️⃣ Connecting to Qdrant at http://localhost:6333...
✅ Connected to Qdrant!

2️⃣ Creating collection 'maintenance_knowledge'...
   ↻ Deleted existing collection
✅ Collection created!

3. Generating embeddings and uploading documents...
   📄 Processing: bearing_failure
   📄 Processing: overheating
   📄 Processing: imbalance
   📄 Processing: electrical_fault
   📄 Processing: general_degradation
   📄 Processing: preventive_maintenance
✅ Uploaded 6 documents to Qdrant!

4. Verifying...
✅ Collection info:
   - Vectors count: 6
   - Points count: 6

======================================================================
✅ QDRANT POPULATION COMPLETE!
======================================================================

📝 Next steps:
   1. Import n8n workflows
   2. Configure Google Gemini credentials in n8n
   3. Configure Qdrant credentials in n8n
   4. Test the AI Agent workflow
```

---

## 🔧 Technical Details

### Embedding Model

- **Model**: `models/embedding-001`
- **Provider**: Google Gemini
- **Dimensions**: 768
- **Task Type**: `retrieval_document` (optimized for RAG)
- **Distance Metric**: Cosine similarity

### Knowledge Base Content

The script populates Qdrant with 6 maintenance procedures:

1. **bearing_failure** - Bearing maintenance procedures
2. **overheating** - Temperature-related issues
3. **imbalance** - Mechanical balance problems
4. **electrical_fault** - Electrical system issues
5. **general_degradation** - General wear and tear
6. **preventive_maintenance** - Preventive maintenance schedules

Each document includes:
- Symptoms
- Root causes
- Step-by-step procedures
- Required tools
- Safety considerations
- Estimated time
- Priority levels

---

## 🔍 Verify Qdrant Collection

### Using API:

```bash
# Check collection info
curl http://localhost:6333/collections/maintenance_knowledge

# Expected response:
{
  "result": {
    "status": "green",
    "points_count": 6,
    "vectors_count": 6,
    ...
  }
}
```

### Using Python:

```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
collection = client.get_collection("maintenance_knowledge")

print(f"Points: {collection.points_count}")
print(f"Vectors: {collection.vectors_count}")
```

### Search Test:

```python
from qdrant_client import QdrantClient
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os

# Setup
client = QdrantClient(url="http://localhost:6333")
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    task_type="retrieval_query"  # Note: use retrieval_query for searches
)

# Generate query embedding
query = "What causes high vibration in motors?"
query_vector = embeddings.embed_query(query)

# Search
results = client.search(
    collection_name="maintenance_knowledge",
    query_vector=query_vector,
    limit=3
)

# Display results
for result in results:
    print(f"Score: {result.score:.3f}")
    print(f"Key: {result.payload['key']}")
    print(f"Content preview: {result.payload['content'][:200]}...\n")
```

---

## 🐛 Troubleshooting

### Issue: "GOOGLE_API_KEY not set"

```bash
# Check if key is in .env
cat .env | grep GOOGLE_API_KEY

# If missing, add it:
echo "GOOGLE_API_KEY=your-key-here" >> .env
```

### Issue: "Failed to connect to Qdrant"

```bash
# Check if Qdrant is running
docker-compose ps qdrant

# Check Qdrant logs
docker-compose logs qdrant

# Restart Qdrant
docker-compose restart qdrant
```

### Issue: "Collection already exists"

The script automatically deletes and recreates the collection. If you want to keep existing data:

```python
# Comment out these lines in populate_qdrant.py:
# try:
#     client.delete_collection(collection_name=QDRANT_COLLECTION)
#     print("   ↻ Deleted existing collection")
# except Exception:
#     pass
```

### Issue: "Embedding generation failed"

```bash
# Test API key
python -c "
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv

load_dotenv()
embeddings = GoogleGenerativeAIEmbeddings(
    model='models/embedding-001',
    google_api_key=os.getenv('GOOGLE_API_KEY')
)
result = embeddings.embed_query('test')
print(f'✅ Embedding generated: {len(result)} dimensions')
"
```

---

## 📚 Integration with n8n

After populating Qdrant, you can use it in n8n workflows:

### 1. Add Qdrant Node

- Add "Qdrant" node to your workflow
- Configure connection:
  - URL: `http://qdrant:6333`
  - Collection: `maintenance_knowledge`

### 2. Add Gemini Embeddings

- Add "Google Gemini" node
- Configure:
  - API Key: Your `GOOGLE_API_KEY`
  - Model: `models/embedding-001`
  - Task Type: `retrieval_query`

### 3. Search Qdrant

```json
{
  "collection": "maintenance_knowledge",
  "query_vector": "{{ $json.embedding }}",
  "limit": 3
}
```

---

## 🎯 Benefits of Gemini Embeddings

| Feature | Gemini | OpenAI |
|---------|--------|--------|
| **Cost** | 💰 Cheaper | 💰💰 More expensive |
| **Dimensions** | 768 | 1536 |
| **Speed** | ⚡ Fast | ⚡ Fast |
| **Quality** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Free Tier** | ✅ Generous | ⚠️ Limited |

---

## 🔄 Re-running the Script

The script is **idempotent** - you can run it multiple times:

```bash
# It will:
# 1. Delete existing collection
# 2. Create new collection
# 3. Re-upload all documents
python extra/populate_qdrant.py
```

This is useful when:
- Updating knowledge base content
- Changing embedding models
- Resetting the collection


---

## 📖 Additional Resources
- [Qdrant Gemini Integration](https://qdrant.tech/documentation/embeddings/gemini/)
- [Google Gemini Embeddings](https://ai.google.dev/tutorials/python_quickstart)
- [LangChain Google GenAI](https://python.langchain.com/docs/integrations/text_embedding/google_generative_ai)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [OpenAI Embeddings Guide](https://platform.openai.com/docs/guides/embeddings)
- [n8n LangChain Nodes](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain/)

---

**System is now ready with full RAG capabilities! 🎉**
