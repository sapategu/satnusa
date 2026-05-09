# Google Gemini Integration Guide

## ✅ What Changed

Your AI Maintenance Assistant now uses **Google Gemini** instead of OpenAI!

### Files Updated:

1. **`src/ai/assistant.py`**
   - ✅ Removed deprecated LangChain v0.x patterns (`LLMChain`, `ChatPromptTemplate`)
   - ✅ Updated to LangChain v1.0+ modern approach (direct `model.invoke()` with messages)
   - ✅ Changed from `ChatOpenAI` → `ChatGoogleGenerativeAI`
   - ✅ All methods now use modern message-based invocation

2. **`src/config.py`**
   - ✅ Added `GOOGLE_API_KEY` configuration
   - ✅ Added `GOOGLE_MODEL` configuration (default: `gemini-1.5-flash`)

3. **`.env.example`**
   - ✅ Added Google API key setup instructions

### Dependencies Installed:
```bash
✅ langchain-google-genai
✅ google-ai-generativelanguage
✅ google-api-core
✅ google-auth
```

---

## 🚀 How to Use

### 1. Get Your Google API Key

Visit: https://aistudio.google.com/app/apikey

Click **"Create API Key"** and copy it.

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your Google API key:

```bash
# Google Gemini Configuration
GOOGLE_API_KEY=AIzaSy...your-actual-api-key-here
GOOGLE_MODEL=gemini-1.5-flash
```

### 3. Choose Your Model

Available Gemini models:

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| `gemini-1.5-flash` | ⚡⚡⚡ Fast | ⭐⭐⭐ Good | 💰 Cheap | Production, high-volume |
| `gemini-1.5-pro` | ⚡⚡ Medium | ⭐⭐⭐⭐⭐ Excellent | 💰💰 Moderate | Complex analysis |
| `gemini-2.0-flash-exp` | ⚡⚡⚡ Fast | ⭐⭐⭐⭐ Great | 💰 Cheap | Experimental features |

**Recommended:** Start with `gemini-1.5-flash` for best cost/performance balance.

---

## 📝 Code Changes (LangChain v1.0+)

### ❌ Old Way (Deprecated):
```python
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([...])
chain = LLMChain(llm=self.llm, prompt=prompt)
result = chain.run(**data)
```

### ✅ New Way (LangChain v1.0+):
```python
from langchain.messages import SystemMessage, HumanMessage

messages = [
    SystemMessage(content="You are an expert..."),
    HumanMessage(content=f"Analyze this: {data}")
]
response = self.llm.invoke(messages)
return response.content
```

**Key Changes:**
- No more `LLMChain` - just call `model.invoke()` directly
- No more `ChatPromptTemplate` - use message objects directly
- Format strings in Python, not in prompt templates
- Access response content via `response.content`

---

## 🧪 Test Your Setup

Run the assistant demo:

```bash
cd /home/sptg/works/satnusa
python src/ai/assistant.py
```

Expected output:
```
✅ AI Assistant initialized with model: gemini-1.5-flash

📋 AUTOMATED MAINTENANCE REPORT:
----------------------------------------------------------------------
[Gemini-generated maintenance report will appear here]

🔧 MAINTENANCE PROCEDURE:
----------------------------------------------------------------------
[Gemini-generated procedure will appear here]

🔍 ROOT CAUSE ANALYSIS:
----------------------------------------------------------------------
[Gemini-generated analysis will appear here]
```

---

## 🔧 Using in Your Code

### Generate Maintenance Reports:
```python
from src.ai.assistant import MaintenanceAssistant

assistant = MaintenanceAssistant()

prediction_data = {
    "equipment_id": "MOTOR-01",
    "equipment_type": "motor",
    "anomaly_detected": True,
    "anomaly_probability": 0.85,
    "rul_days": 5.5,
    "failure_type": "bearing_failure",
    "risk_level": "critical",
    "vibration_rms": 6.2,
    "temperature": 72.0,
    "current": 13.5,
    "acoustic_db": 78.0
}

report = assistant.generate_maintenance_report(prediction_data)
print(report)
```

### Root Cause Analysis:
```python
import pandas as pd

sensor_data = pd.DataFrame({
    'vibration_rms': [4.5, 5.0, 5.5, 6.0, 6.5],
    'temperature': [65, 68, 70, 72, 75],
    'current': [12, 12.5, 13, 13.5, 14]
})

analysis = assistant.analyze_root_cause(sensor_data, "bearing_failure")
print(analysis)
```

### Get Maintenance Procedures:
```python
procedure = assistant.get_maintenance_procedure(
    failure_type="bearing_failure",
    urgency="critical"
)
print(procedure)
```

### Answer Questions:
```python
answer = assistant.answer_question(
    question="What causes bearing failure?",
    context={"equipment_id": "MOTOR-01", "vibration": 6.2}
)
print(answer)
```

---

## 🌐 API Integration

The assistant is already integrated into your FastAPI endpoints:

```bash
# Start the API
uvicorn src.api.main:app --reload

# The /predict endpoint will automatically use Gemini
# for generating maintenance recommendations
```

---

## 💡 Tips

1. **API Key Security**: Never commit your `.env` file to git
2. **Rate Limits**: Gemini has generous free tier limits, but monitor usage
3. **Model Selection**: Use `flash` for speed, `pro` for quality
4. **Error Handling**: The assistant falls back to basic reports if Gemini is unavailable
5. **Cost Optimization**: `gemini-1.5-flash` is very affordable for production use

---

## 📊 Comparison: Gemini vs OpenAI

| Feature | Gemini 1.5 Flash | GPT-4o-mini |
|---------|------------------|-------------|
| Speed | Very Fast ⚡⚡⚡ | Fast ⚡⚡ |
| Cost (per 1M tokens) | ~$0.075 | ~$0.15 |
| Context Window | 1M tokens | 128K tokens |
| Multimodal | ✅ Images, Video, Audio | ✅ Images, Audio |
| Best For | Production, high-volume | General purpose |

**Winner for this use case:** Gemini 1.5 Flash (faster, cheaper, larger context)

---

## ❓ Troubleshooting

### Issue: "⚠️ Warning: Google API key not set"
**Solution:** Make sure `GOOGLE_API_KEY` is set in your `.env` file

### Issue: Import errors
**Solution:** Reinstall dependencies:
```bash
uv add langchain-google-genai
```

### Issue: "AI assistant not available"
**Solution:** Check if your API key is valid at https://aistudio.google.com

### Issue: Slow responses
**Solution:** Switch to `gemini-2.0-flash-exp` for faster inference

---

## 🎉 Ready to Use!

Your predictive maintenance system now uses Google Gemini for:
- ✅ Automated maintenance reports
- ✅ Root cause analysis
- ✅ Maintenance procedure generation
- ✅ Question answering
- ✅ All AI-powered features

**Compatible with LangChain v1.0+** and using modern best practices!
