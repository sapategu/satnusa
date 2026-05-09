# Using AI Agent Nodes in n8n for Predictive Maintenance

## Overview

I've created **two enhanced n8n workflows** that leverage AI Agent nodes for more intelligent automation:

---

## 🤖 Workflow 1: AI Agent - Intelligent Maintenance Analysis

**File**: `config/n8n/workflow_ai_agent_analysis.json`

### Features

This workflow uses multiple AI nodes to create an intelligent analysis pipeline:

#### 1. **AI Agent Node** - Equipment Analysis
- **Type**: `@n8n/n8n-nodes-langchain.agent`
- **Purpose**: Analyzes equipment data like an expert maintenance engineer
- **Provides**:
  - Severity assessment (Critical/High/Medium/Low)
  - Root cause analysis based on sensor patterns
  - Immediate action recommendations
  - Timeline for maintenance
  - Risk factor identification

#### 2. **Basic LLM Chain** - Alert Formatting
- **Type**: `@n8n/n8n-nodes-langchain.chainLlm`
- **Purpose**: Formats AI analysis into structured alerts
- **Outputs**:
  - Telegram message (concise, 300 chars)
  - Email subject line
  - Priority flag (P1/P2/P3/P4)
  - Urgency level

#### 3. **Question and Answer Chain** - Maintenance Procedures
- **Type**: `@n8n/n8n-nodes-langchain.chainRetrievalQa`
- **Purpose**: Retrieves specific maintenance procedures from knowledge base
- **Uses**: In-context documentation about bearing failures, overheating, etc.

#### 4. **Memory Buffer**
- **Type**: `@n8n/n8n-nodes-langchain.memoryBufferWindow`
- **Purpose**: Maintains conversation context across executions
- **Benefit**: AI remembers previous analyses for better insights

### Workflow Flow

```
Schedule (30 min) 
    ↓
Get Equipment Status
    ↓
Filter Issues
    ↓
├─ Get Prediction
└─ Get Historical Data
    ↓
Merge Data
    ↓
Prepare Context
    ↓
├─ AI Agent → Analyze Equipment → Format Alert
│       ↓                              ↓
│   OpenAI GPT-4               ├─ Telegram
│   + Memory Buffer            ├─ Email
│                              └─ Log to InfluxDB
│
└─ Q&A Chain → Get Procedures
        ↓
    OpenAI + Knowledge Base
```

### What Makes This Special

✅ **AI Agent** acts as an expert maintenance engineer, not just pattern matching
✅ **Context-aware** - uses memory to track equipment history
✅ **Multi-step reasoning** - analyzes trends, not just current values
✅ **Natural language** - generates human-readable reports
✅ **RAG (Retrieval Augmented Generation)** - pulls from maintenance knowledge base

---

## 💬 Workflow 2: AI Agent - Interactive Equipment Q&A

**File**: `config/n8n/workflow_ai_agent_qa.json`

### Features

This workflow creates an **interactive chatbot** for maintenance teams:

#### Webhook Endpoint
```
POST http://localhost:5678/webhook/equipment-assistant
{
  "question": "What's the health status of MOTOR-01?",
  "equipment_id": "MOTOR-01"
}
```

#### AI Agent with Conversation Memory
- Answers natural language questions about equipment
- Maintains conversation history per equipment
- Provides context-aware responses
- References real-time data from your API

### Example Questions

```bash
# General health check
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Which equipment needs attention today?",
    "equipment_id": "all"
  }'

# Specific equipment
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Should I schedule maintenance for MOTOR-01?",
    "equipment_id": "MOTOR-01"
  }'

# Follow-up question (uses memory)
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What about its vibration trends?",
    "equipment_id": "MOTOR-01"
  }'
```

---

## 🎯 How to Use These Workflows

### Step 1: Install n8n AI Nodes

The AI nodes should be included in recent n8n versions, but ensure you have:

```bash
# Check n8n version (should be ≥1.0)
docker exec satnusa_n8n n8n --version

# Update if needed
docker-compose pull n8n
docker-compose up -d n8n
```

### Step 2: Configure OpenAI Credentials

1. Open n8n: http://localhost:5678
2. Go to **Settings → Credentials**
3. Add **OpenAI Credentials**:
   - Name: "OpenAI account"
   - API Key: Your OpenAI API key
   - Save

### Step 3: Import Workflows

1. In n8n, click **Workflows → Import from File**
2. Import both workflows:
   - `config/n8n/workflow_ai_agent_analysis.json`
   - `config/n8n/workflow_ai_agent_qa.json`

### Step 4: Activate Workflows

1. **Intelligent Maintenance Analysis**: Click "Active" toggle
   - Runs every 30 minutes automatically
   - Analyzes equipment with issues
   - Sends intelligent alerts

2. **Interactive Q&A**: Click "Active" toggle
   - Always listening for questions
   - Webhook URL shown in workflow

---

## 🔍 AI Node Types Explained

### From Your Screenshot

| Node | Purpose in Our Workflows |
|------|-------------------------|
| **AI Agent** | Main intelligent analyst - makes decisions, analyzes patterns |
| **OpenAI** | GPT-4/GPT-4o-mini for natural language understanding |
| **Basic LLM Chain** | Simple prompt → response for formatting tasks |
| **Question and Answer Chain** | RAG for maintenance procedures |
| **Memory Buffer** | Conversation history for context |

### Not Yet Used (But You Can Add)

| Node | Potential Use |
|------|--------------|
| **Anthropic** | Alternative to OpenAI (Claude models) |
| **Google Gemini** | Another LLM option |
| **Information Extractor** | Extract structured data from sensor logs |
| **Text Classifier** | Classify failure types from descriptions |
| **Sentiment Analysis** | Analyze maintenance team feedback |
| **Summarization Chain** | Summarize daily maintenance reports |

---

## 🚀 Testing the AI Workflows

### Test Intelligent Analysis

```bash
# 1. Start your API and services
docker-compose up -d
python main_pipeline.py --mode full --duration 5

# 2. Manually trigger the workflow in n8n
# Or wait 30 minutes for automatic run

# 3. Check output
# - Telegram (if configured)
# - Email (if configured)
# - InfluxDB logs
```

### Test Q&A Chatbot

```bash
# Ask a question
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the current health score of MOTOR-01?",
    "equipment_id": "MOTOR-01"
  }'

# Response:
{
  "question": "What is the current health score of MOTOR-01?",
  "equipment_id": "MOTOR-01",
  "answer": "Based on the latest data, MOTOR-01 has a health score of 85%, which indicates good operational condition. The vibration levels are within normal range at 2.3 mm/s, and temperature is stable at 52°C. No immediate maintenance is required, but I recommend monitoring the vibration trend as it has increased slightly over the past week.",
  "timestamp": "2025-11-12T10:30:00.000Z"
}
```

---

## 💡 Advanced Customizations

### Add Your Own Tools to AI Agent

Edit the AI Agent node to include custom tools:

```json
{
  "tools": [
    {
      "name": "check_spare_parts",
      "description": "Check if spare parts are available in inventory",
      "parameters": {
        "equipment_type": "string",
        "part_name": "string"
      }
    },
    {
      "name": "schedule_maintenance",
      "description": "Schedule maintenance in CMMS system",
      "parameters": {
        "equipment_id": "string",
        "date": "string",
        "priority": "string"
      }
    }
  ]
}
```

### Integrate with Your Knowledge Base

Replace the in-context documentation with:

- **Vector Store** (Pinecone, Qdrant)
- **File-based** (Load PDFs, manuals)
- **Database** (PostgreSQL with embeddings)

### Add Multi-Language Support

```javascript
// In AI Agent prompt
const systemMessage = `You are a maintenance assistant. 
Respond in the user's language.
Supported: English, Indonesian, Spanish, Chinese.`;
```

---

## 📊 Comparison: Traditional vs AI Agent Workflows

| Feature | Traditional Workflow | AI Agent Workflow |
|---------|---------------------|-------------------|
| **Alert Logic** | Hard-coded thresholds | Context-aware reasoning |
| **Root Cause** | Rule-based lookup | Pattern analysis with LLM |
| **Recommendations** | Static templates | Dynamic, situation-specific |
| **Learning** | Manual rule updates | Learns from interactions |
| **Language** | Fixed format | Natural language |
| **Flexibility** | Rigid logic | Adapts to new scenarios |

---

## 🎓 Next Steps

### For Training

1. **Demo the Q&A chatbot** - Show how technicians can ask questions
2. **Explain AI Agent reasoning** - Show the analysis output
3. **Compare with rule-based** - Show difference in insights

### For Production

1. **Configure credentials** properly (OpenAI, Telegram, Email)
2. **Tune prompts** based on your specific equipment
3. **Add more knowledge** to the RAG system
4. **Monitor token usage** (OpenAI costs)
5. **Set up fallbacks** if AI is unavailable

---

## 💰 Cost Considerations

### OpenAI API Costs (Approximate)

- **GPT-4o-mini**: $0.15 per 1M input tokens, $0.60 per 1M output tokens
- **GPT-4o**: $2.50 per 1M input tokens, $10 per 1M output tokens

**Estimated monthly cost** (100 analyses/day):
- With GPT-4o-mini: ~$5-10/month
- With GPT-4o: ~$30-50/month

### Optimization Tips

1. Use **GPT-4o-mini** for routine analysis
2. Use **GPT-4o** only for critical decisions
3. **Cache** common questions
4. Set **max_tokens** limits
5. Use **temperature: 0.2-0.3** for consistency

---

## 🆘 Troubleshooting

### AI Agent Not Working

```bash
# Check OpenAI credentials
# In n8n: Settings → Credentials → OpenAI

# Test with a simple workflow first
# Create: Webhook → OpenAI → Respond
```

### "Model not found" Error

- Ensure you have access to GPT-4 (requires paid account)
- Use `gpt-4o-mini` or `gpt-3.5-turbo` as fallback

### Memory Not Working

- Check session key is consistent
- Verify memory buffer is connected to AI Agent node

---

## 📚 Additional Resources

- [n8n AI Nodes Documentation](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain/)
- [LangChain Documentation](https://docs.langchain.com/)
- [OpenAI API Guide](https://platform.openai.com/docs/)

---

**You now have intelligent, AI-powered maintenance workflows! 🎉**

These workflows go beyond simple automation - they provide actual intelligent analysis and decision support for your maintenance team.
