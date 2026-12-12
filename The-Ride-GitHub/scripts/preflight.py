"""Read-only checks. Does not print credentials or invoke a model."""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent/'.env')
from app.providers import graph, graph_enabled, model_enabled
required=(['NEO4J_URI','NEO4J_PASSWORD'] if graph_enabled() else [])
required+=['OPENAI_API_KEY'] if model_enabled() else []
missing=[k for k in required if not os.getenv(k)]
if missing:
    print('Missing settings:',', '.join(missing)); raise SystemExit(1)
if graph_enabled():
    try:
        with graph() as driver: driver.verify_connectivity()
        print('Neo4j connectivity: OK')
    except Exception as exc:
        print('Neo4j connectivity failed:',type(exc).__name__); raise SystemExit(1)
from dapr.ext.workflow import WorkflowRuntime
print('Dapr SDK import: OK')
if model_enabled():
    from crewai import LLM
    print('CrewAI SDK import: OK; credentials present; inference NOT tested.')
print('Ready for a workflow test. See DEMO-EN.md.')
