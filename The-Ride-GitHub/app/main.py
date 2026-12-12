import hashlib
import os
import secrets
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Header
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .models import RunRequest, Decision

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')
MODE = os.getenv('ENGINE', 'preview')
PROVIDERS = os.getenv('PROVIDERS', 'preview')
BOOT_ID = secrets.token_hex(6)
engine = None
start_lock = threading.Lock()


@asynccontextmanager
async def lifespan(app):
    global engine
    if MODE not in ('preview', 'diagrid') or PROVIDERS not in ('preview', 'live'):
        raise RuntimeError('ENGINE must be preview/diagrid; PROVIDERS must be preview/live')
    from .providers import init_graph, graph_enabled, model_enabled
    if graph_enabled() or model_enabled():
        required = (['NEO4J_URI', 'NEO4J_PASSWORD'] if graph_enabled() else []) + (['OPENAI_API_KEY'] if model_enabled() else [])
        for key in required:
            if not os.getenv(key):
                raise RuntimeError(f'Missing {key}; see .env.example')
    if graph_enabled():
        init_graph()
    if MODE == 'diagrid':
        from .diagrid_engine import DiagridEngine
        engine = DiagridEngine()
    else:
        from .preview import PreviewEngine
        engine = PreviewEngine(os.getenv('PREVIEW_DB', str(ROOT / '.data' / 'preview.sqlite3')))
    yield
    engine.close()


app = FastAPI(title='The Ride — Durable Journey', lifespan=lifespan)


@app.middleware('http')
async def same_origin(request, call_next):
    if request.method in ('POST', 'PUT', 'DELETE'):
        origin = request.headers.get('origin')
        if origin and urlparse(origin).netloc != request.headers.get('host'):
            return JSONResponse({'detail': 'Cross-origin mutation refused'}, status_code=403)
    response = await call_next(request)
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


def owner(token):
    if not token or not 32 <= len(token) <= 256:
        raise HTTPException(401, 'Missing journey access token')
    return hashlib.sha256(token.encode()).hexdigest()


def owned(id, token):
    digest = owner(token)
    run = engine.get(id)
    if not run or not secrets.compare_digest(run['input'].get('owner', ''), digest):
        raise HTTPException(404, 'Journey not found')
    return run


def public(run):
    return {k: v for k, v in run.items() if k != 'input'}


@app.get('/api/health')
def health():
    from .providers import graph_enabled, model_enabled
    return {'ok': True, 'engine': MODE, 'providers': PROVIDERS, 'boot_id': BOOT_ID,
            'demo_controls': os.getenv('ENABLE_DEMO_CONTROLS') == '1',
            'services': {'diagrid': 'enabled' if MODE == 'diagrid' else 'not connected',
                         'crewai': 'enabled' if model_enabled() else 'scripted preview',
                         'neo4j': 'enabled' if graph_enabled() else 'local SQLite',
                         'nasiko': 'gateway configured' if model_enabled() and
                            os.getenv('NASIKO_GATEWAY') == '1' else 'not connected'}}


@app.post('/api/runs')
def start(req: RunRequest, x_journey_token: str = Header(default='')):
    data = {**req.model_dump(), 'owner': owner(x_journey_token)}
    if req.fault != 'none' and os.getenv('ENABLE_DEMO_CONTROLS') != '1':
        raise HTTPException(403, 'Fault injection is disabled')
    with start_lock:
        old = engine.get(req.id)
        if old:
            owned(req.id, x_journey_token)
            if old['input'] != data:
                raise HTTPException(409, 'This run ID already belongs to different input')
            return public(old)
        return public(engine.start(data))


@app.get('/api/runs/{id}')
def status(id: str, x_journey_token: str = Header(default='')):
    return public(owned(id, x_journey_token))


@app.post('/api/runs/{id}/decision')
def decision(id: str, choice: Decision, x_journey_token: str = Header(default='')):
    run = owned(id, x_journey_token)
    if run['stage'] not in ('approval', 'commit', 'completed', 'declined'):
        raise HTTPException(409, 'The proposal is not ready for approval')
    return public(engine.decision(id, choice.approved))


@app.post('/api/demo/crash')
def crash(request: Request, x_demo_action: str = Header(default='')):
    if (os.getenv('ENABLE_DEMO_CONTROLS') != '1' or x_demo_action != 'crash-worker'
            or request.client.host not in ('127.0.0.1', '::1', 'testclient')):
        raise HTTPException(403, 'Local demo controls are disabled')
    # Abrupt termination, no graceful shutdown or final save; never auto-restarted here.
    threading.Timer(.25, lambda: os._exit(137)).start()
    return {'message': 'Worker exits in 250ms. Restart with the same launch command.'}


app.mount('/', StaticFiles(directory=ROOT / 'web', html=True), name='web')
