# 🛠️ Utility Scripts

This directory contains utility scripts for setting up and managing the Predictive Maintenance system.

## 📋 Available Scripts

### 1. **import_n8n_workflows.sh** - Import n8n Workflows

Automatically imports all workflow definitions from `config/n8n/` into your running n8n instance.

**Usage:**
```bash
bash scripts/import_n8n_workflows.sh
```

**Prerequisites:**
- n8n container must be running (`docker ps | grep satnusa_n8n`)
- Workflows exist in `config/n8n/` directory

**What it does:**
1. ✅ Waits for n8n to be ready
2. ✅ Imports all 4 workflow JSON files:
   - `workflow_mqtt_ingestion.json`
   - `workflow_scheduled_predictions.json`
   - `workflow_ai_agent_analysis.json`
   - `workflow_ai_agent_qa.json`
3. ✅ Shows import progress and results

**After import:**
- Access n8n UI: http://localhost:5678
- Username: `admin`
- Password: `admin123`
- Configure credentials for each workflow
- Activate the workflows

---

## 🔧 Common Issues & Solutions

### n8n container not found
```bash
# Check if container is running
docker ps | grep satnusa_n8n

# If not running, start it:
docker-compose up -d n8n
```

### Permission denied when running script
```bash
# Make script executable
chmod +x scripts/import_n8n_workflows.sh
```

### Workflows already exist
The script will skip workflows that are already imported. To reimport:
1. Delete workflows in n8n UI
2. Run the script again

### Connection refused error
Wait a few more seconds for n8n to fully start up:
```bash
# Check n8n health
curl http://localhost:5678/healthz
```

---

## 📝 Creating New Scripts

When adding new utility scripts to this directory:

1. **Make it executable:**
   ```bash
   chmod +x scripts/your_script.sh
   ```

2. **Add shebang:**
   ```bash
   #!/bin/bash
   ```

3. **Include error handling:**
   ```bash
   set -e  # Exit on error
   ```

4. **Add documentation:**
   - Document in this README
   - Add comments in the script
   - Include usage examples

5. **Use consistent naming:**
   - Use lowercase with underscores: `import_workflows.sh`
   - Use descriptive names

---

## 🚀 Quick Reference

| Script | Purpose | When to Use |
|--------|---------|-------------|
| `import_n8n_workflows.sh` | Import n8n workflows | After first n8n container start |

---

## 📚 Related Documentation

- [Setup Guide](../docs/steps.md) - Complete system setup
- [n8n Configuration](../config/n8n/README.md) - Workflow details
- [Docker Compose](../docker-compose.yml) - Service configuration

---

## 🔍 Script Testing

Before committing new scripts, test them:

```bash
# Test in clean environment
docker-compose down -v
docker-compose up -d
bash scripts/your_script.sh
```

---

**Need help?** Check the main [README.md](../README.md) or [docs/steps.md](../docs/steps.md)
