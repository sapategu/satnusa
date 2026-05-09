"""
Installation & System Check Script
Validates that all components are properly installed and configured
"""
import sys
import os
import subprocess
from importlib import import_module

def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def check_python_version():
    """Check Python version"""
    print("\n🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 11:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} (requires 3.11+)")
        return False

def check_python_packages():
    """Check required Python packages"""
    print("\n📦 Checking Python packages...")
    
    required = [
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('sklearn', 'scikit-learn'),
        ('influxdb_client', 'influxdb-client'),
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('paho', 'paho-mqtt'),
        ('langchain', 'langchain'),
        ('joblib', 'joblib'),
    ]
    
    missing = []
    for module, package in required:
        try:
            import_module(module)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print("\n   To install missing packages:")
        print(f"   pip install {' '.join(missing)}")
        return False
    
    return True

def check_docker():
    """Check if Docker is installed and running"""
    print("\n🐳 Checking Docker...")
    
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✅ Docker installed: {result.stdout.strip()}")
        else:
            print("❌ Docker not found")
            return False
    except Exception as e:
        print(f"❌ Docker not found: {e}")
        return False
    
    # Check if Docker daemon is running
    try:
        result = subprocess.run(['docker', 'ps'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Docker daemon is running")
            return True
        else:
            print("❌ Docker daemon not running")
            return False
    except Exception as e:
        print(f"❌ Docker daemon not accessible: {e}")
        return False

def check_docker_compose():
    """Check if Docker Compose is available"""
    print("\n🐳 Checking Docker Compose...")
    
    try:
        result = subprocess.run(['docker-compose', '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"   ✅ Docker Compose: {result.stdout.strip()}")
            return True
    except Exception:
        pass
    
    # Try docker compose (V2)
    try:
        result = subprocess.run(['docker', 'compose', 'version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"   ✅ Docker Compose V2: {result.stdout.strip()}")
            return True
    except Exception:
        pass
    
    print("❌ Docker Compose not found")
    return False

def check_env_file():
    """Check if .env file exists"""
    print("\n📝 Checking configuration...")
    
    if os.path.exists('.env'):
        print("   ✅ .env file exists")
        
        # Check if OpenAI key is set
        with open('.env', 'r') as f:
            content = f.read()
            if 'OPENAI_API_KEY=sk-' in content:
                print("   ✅ OpenAI API key configured")
            else:
                print("   ⚠️  OpenAI API key not set (AI features will be limited)")
        
        return True
    else:
        print("   ⚠️  .env file not found")
        print("   Creating from template...")
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            print("   ✅ .env created from .env.example")
            print("   ⚠️  Please edit .env and add your OPENAI_API_KEY")
        return True

def check_directory_structure():
    """Check if required directories exist"""
    print("\n📁 Checking directory structure...")
    
    required_dirs = [
        'src',
        'src/sensors',
        'src/database',
        'src/models',
        'src/ai',
        'src/api',
        'config',
        'data',
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"   ✅ {dir_path}/")
        else:
            print(f"   ❌ {dir_path}/ - MISSING")
            all_exist = False
    
    # Create models directory if needed
    if not os.path.exists('models'):
        os.makedirs('models')
        print("   ✅ models/ (created)")
    else:
        print("   ✅ models/")
    
    return all_exist

def check_docker_services():
    """Check if Docker services are running"""
    print("\n🔍 Checking Docker services...")
    
    try:
        result = subprocess.run(['docker-compose', 'ps'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode != 0:
            # Try docker compose V2
            result = subprocess.run(['docker', 'compose', 'ps'], 
                                  capture_output=True, text=True, timeout=10)
        
        if 'influxdb' in result.stdout and 'Up' in result.stdout:
            print("   ✅ InfluxDB is running")
        else:
            print("   ⚠️  InfluxDB not running (start with: docker-compose up -d)")
        
        if 'grafana' in result.stdout and 'Up' in result.stdout:
            print("   ✅ Grafana is running")
        else:
            print("   ⚠️  Grafana not running")
        
        if 'n8n' in result.stdout and 'Up' in result.stdout:
            print("   ✅ n8n is running")
        else:
            print("   ⚠️  n8n not running")
        
        if 'mosquitto' in result.stdout and 'Up' in result.stdout:
            print("   ✅ MQTT is running")
        else:
            print("   ⚠️  MQTT not running")
        
        return True
    except Exception as e:
        print(f"   ⚠️  Could not check services: {e}")
        print("   Services may not be started yet")
        return True

def print_next_steps():
    """Print next steps for user"""
    print("\n" + "=" * 70)
    print("  NEXT STEPS")
    print("=" * 70)
    
    print("""
1️⃣  Start Docker services:
   ./quickstart.sh
   OR
   docker-compose up -d

2️⃣  Run the complete pipeline:
   python main_pipeline.py --mode full --duration 10

3️⃣  Access the services:
   📊 InfluxDB:  http://localhost:8086
   📈 Grafana:   http://localhost:3000
   🔄 n8n:       http://localhost:5678
   🌐 API:       http://localhost:8000/docs

4️⃣  Try the interactive workshop:
   python workshop_training.py

5️⃣  Import Grafana dashboard:
   - Open http://localhost:3000
   - Go to Dashboards → Import
   - Upload: config/grafana/dashboard_predictive_maintenance.json

📚 Documentation:
   - README.md - Complete guide
   - QUICK_REFERENCE.md - Cheat sheet
   - PROJECT_STRUCTURE.md - Architecture details

🆘 Need help? Check README.md troubleshooting section
""")

def main():
    print_header("PREDICTIVE MAINTENANCE SYSTEM - INSTALLATION CHECK")
    
    print("""
This script will verify that your system has all required components
installed and properly configured.
""")
    
    all_ok = True
    
    # Run checks
    all_ok &= check_python_version()
    all_ok &= check_python_packages()
    all_ok &= check_docker()
    all_ok &= check_docker_compose()
    all_ok &= check_env_file()
    all_ok &= check_directory_structure()
    check_docker_services()  # Don't fail if services aren't running yet
    
    # Summary
    print("\n" + "=" * 70)
    if all_ok:
        print("  ✅ SYSTEM CHECK PASSED!")
        print("  All required components are installed and configured.")
    else:
        print("  ⚠️  SYSTEM CHECK INCOMPLETE")
        print("  Some components are missing. Please install them first.")
    print("=" * 70)
    
    # Next steps
    print_next_steps()

if __name__ == "__main__":
    main()
