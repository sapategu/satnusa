#!/usr/bin/env python3
"""
Populate Qdrant Vector Database with Maintenance Knowledge
This script loads maintenance procedures into Qdrant for RAG-based Q&A
"""
import sys
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "maintenance_knowledge")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Maintenance knowledge base
MAINTENANCE_KNOWLEDGE = {
    "bearing_failure": """
# Bearing Failure

**Symptoms:**
- High vibration (>5 mm/s RMS)
- Elevated acoustic emissions (>75 dB)
- Grinding or rumbling noise
- Possible temperature increase

**Root Causes:**
- Poor lubrication (most common)
- Contamination (dirt, moisture)
- Misalignment
- Overloading
- Fatigue (end of service life)

**Procedure:**
1. Lock out/tag out equipment immediately
2. Remove bearing using bearing puller
3. Inspect shaft and housing for damage
4. Clean shaft and housing thoroughly
5. Install new bearing with hydraulic press
6. Check alignment with dial indicator (<0.002" TIR)
7. Lubricate per manufacturer specifications
8. Run-in at 50% speed for 30 minutes

**Tools Required:**
- Bearing puller
- Hydraulic press
- Alignment tools (dial indicator)
- Torque wrench
- Cleaning supplies

**Safety:**
- Lock out/tag out required
- Wear safety glasses and gloves
- Avoid rotating parts

**Estimated Time:** 4-6 hours
**Priority:** Critical (P1)
""",
    "overheating": """
# Overheating

**Symptoms:**
- Temperature >80°C
- Hot to touch
- Thermal shutdowns
- Reduced performance

**Root Causes:**
- Poor ventilation
- Excessive load
- Failing cooling fan
- Blocked air passages
- Electrical issues

**Procedure:**
1. Reduce load to 75% rated capacity
2. Inspect and clean cooling fans and air filters
3. Check for blocked ventilation passages
4. Verify proper clearances around motor
5. Inspect electrical connections for loose terminals
6. Test thermal sensors and replace if faulty
7. Monitor temperature during 2-hour test run
8. Verify proper airflow direction

**Tools Required:**
- Infrared thermometer
- Cleaning supplies (compressed air, brushes)
- Multimeter
- Torque wrench

**Safety:**
- De-energize equipment
- Wait for cool-down before touching
- Use heat-resistant gloves

**Estimated Time:** 2-3 hours
**Priority:** High (P2)
""",
    "imbalance": """
# Imbalance

**Symptoms:**
- High vibration at 1x rotation frequency
- Lateral movement
- Bearing wear
- Shaft deflection

**Root Causes:**
- Uneven mass distribution
- Missing balance weights
- Bent shaft
- Eccentric mounting
- Material buildup

**Procedure:**
1. Stop equipment and lock out
2. Perform vibration analysis to confirm 1x frequency
3. Mark heavy spot using vibration phase angle
4. Remove for shop balancing if >2.0 mm/s
5. Perform dynamic balancing on balancing machine
6. Re-install and verify vibration <1.5 mm/s
7. Document final vibration readings
8. Check coupling alignment

**Tools Required:**
- Vibration analyzer
- Balancing machine
- Precision weights
- Phase strobe light

**Safety:**
- Secure rotating parts during balancing
- Follow balancing machine safety procedures
- Wear hearing protection

**Estimated Time:** 3-5 hours
**Priority:** Medium (P2)
""",
    "electrical_fault": """
# Electrical Fault

**Symptoms:**
- High current draw (>120% rated)
- Tripping breakers
- Burning smell
- Phase imbalance
- Reduced torque

**Root Causes:**
- Phase imbalance
- Insulation breakdown
- Shorted windings
- Loose connections
- Ground faults

**Procedure:**
1. De-energize and lock out immediately
2. Perform insulation resistance test (>10 MΩ required)
3. Check phase voltage balance (<2% variation)
4. Inspect all electrical connections for tightness
5. Test winding resistance (phase-to-phase and phase-to-ground)
6. If insulation <1 MΩ, motor requires rewind or replacement
7. Test run with current monitoring on all phases
8. Verify proper grounding

**Tools Required:**
- Multimeter
- Megohmmeter (insulation tester)
- Clamp meter
- Torque screwdriver
- Phase rotation tester

**Safety:**
- Lock out/tag out mandatory
- Verify zero voltage before touching
- Use insulated tools
- Follow arc flash safety procedures

**Estimated Time:** 2-4 hours
**Priority:** Critical (P1)
""",
    "general_degradation": """
# General Degradation

**Symptoms:**
- Gradual performance decline
- Increasing vibration
- Rising temperature
- Reduced efficiency
- Minor leaks

**Root Causes:**
- Normal wear and tear
- Aging components
- Lack of preventive maintenance
- Environmental factors

**Procedure:**
1. Perform comprehensive condition assessment
2. Check all fluid levels and top up as needed
3. Lubricate all grease points per schedule
4. Tighten all mounting bolts to specification
5. Replace worn belts and couplings
6. Clean and inspect electrical cabinet
7. Update maintenance records
8. Schedule detailed inspection within 30 days

**Tools Required:**
- Standard hand tools
- Grease gun
- Torque wrench
- Cleaning supplies
- Vibration pen (for quick checks)

**Safety:**
- Follow equipment-specific safety procedures
- Wear appropriate PPE

**Estimated Time:** 1-2 hours
**Priority:** Low (P3)
""",
    "preventive_maintenance": """
# Preventive Maintenance Schedule

**Daily Checks:**
- Visual inspection for leaks
- Listen for abnormal sounds
- Check operating temperature
- Verify proper operation

**Weekly Checks:**
- Vibration readings (trending)
- Check oil/grease levels
- Inspect belts and couplings
- Clean filters

**Monthly Checks:**
- Detailed vibration analysis
- Thermal imaging
- Electrical measurements
- Alignment verification

**Quarterly Checks:**
- Oil/fluid analysis
- Bearing inspection
- Seal replacement if needed
- Comprehensive testing

**Annual Checks:**
- Complete overhaul assessment
- Replace wear parts
- Update documentation
- Training refresher

**Best Practices:**
- Keep detailed maintenance logs
- Trend all measurements
- Address issues early
- Follow manufacturer guidelines
""",
}


def get_embeddings(text: str) -> list:
    """Generate embeddings using Google Gemini via LangChain"""
    if not GOOGLE_API_KEY:
        print("❌ GOOGLE_API_KEY not set. Cannot generate embeddings.")
        print("💡 Set GOOGLE_API_KEY in .env file")
        print("   Get your key from: https://aistudio.google.com/app/apikey")
        sys.exit(1)
    
    # Initialize Gemini embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=GOOGLE_API_KEY,
        task_type="retrieval_document"
    )
    
    # Generate embedding
    embedding = embeddings.embed_query(text)
    
    return embedding


def populate_qdrant():
    """Populate Qdrant with maintenance knowledge"""
    print("=" * 70)
    print("POPULATING QDRANT VECTOR DATABASE")
    print("=" * 70)
    
    # Connect to Qdrant
    print(f"\n1️⃣ Connecting to Qdrant at {QDRANT_URL}...")
    try:
        client = QdrantClient(url=QDRANT_URL)
        print("✅ Connected to Qdrant!")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        print("\n💡 TIP: Make sure Qdrant is running:")
        print("   docker-compose up -d qdrant")
        return False
    
    # Create collection
    print(f"\n2️⃣ Creating collection '{QDRANT_COLLECTION}'...")
    try:
        # Delete collection if exists
        try:
            client.delete_collection(collection_name=QDRANT_COLLECTION)
            print("   ↻ Deleted existing collection")
        except Exception:
            pass
        
        # Create new collection (768 dimensions for Gemini embedding-001)
        client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(size=768, distance=Distance.COSINE),
        )
        print("✅ Collection created!")
    except Exception as e:
        print(f"❌ Failed to create collection: {e}")
        return False
    
    # Generate embeddings and upload
    print("\n 3. Generating embeddings and uploading documents...")
    
    points = []
    for idx, (key, content) in enumerate(MAINTENANCE_KNOWLEDGE.items()):
        print(f"   📄 Processing: {key}")
        
        try:
            # Generate embedding
            embedding = get_embeddings(content)
            
            # Create point
            point = PointStruct(
                id=idx,
                vector=embedding,
                payload={
                    "key": key,
                    "content": content,
                    "type": "maintenance_procedure"
                }
            )
            points.append(point)
            
        except Exception as e:
            print(f"   ❌ Error processing {key}: {e}")
            continue
    
    # Upload all points
    try:
        client.upsert(
            collection_name=QDRANT_COLLECTION,
            points=points
        )
        print(f"✅ Uploaded {len(points)} documents to Qdrant!")
    except Exception as e:
        print(f"❌ Failed to upload: {e}")
        return False
    
    # Verify
    print("\n4. Verifying...")
    try:
        collection_info = client.get_collection(collection_name=QDRANT_COLLECTION)
        print("✅ Collection info:")
        print(f"   - Vectors count: {collection_info.vectors_count}")
        print(f"   - Points count: {collection_info.points_count}")
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("✅ QDRANT POPULATION COMPLETE!")
    print("=" * 70)
    print("\n📝 Next steps:")
    print("   1. Import n8n workflows")
    print("   2. Configure Google Gemini credentials in n8n")
    print("   3. Configure Qdrant credentials in n8n")
    print("   4. Test the AI Agent workflow")
    
    return True


if __name__ == "__main__":
    success = populate_qdrant()
    sys.exit(0 if success else 1)
