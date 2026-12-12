"""HTTP/process integration tests. SQLite preview evidence, not Diagrid cloud proof."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import uuid
import httpx
import pytest

ROOT = Path(__file__).resolve().parent.parent


def wait_until(fn, timeout=15):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:
            result=fn()
            if result:
                return result
        except (httpx.TransportError, KeyError):
            pass
        time.sleep(.1)
    raise AssertionError('Condition did not become true')


@pytest.fixture
def service(tmp_path):
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    env={**os.environ,'ENGINE':'preview','PROVIDERS':'preview','MEMORY_PROVIDER':'preview','MODEL_PROVIDER':'preview','ENABLE_DEMO_CONTROLS':'1',
         'PREVIEW_DB':str(tmp_path/'state.sqlite3'),'PREVIEW_STEP_SECONDS':'.05','SLOW_SECONDS':'2'}
    client=httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=3,
                        headers={'X-Journey-Token':'test-owner-'+'a'*40})
    class Service:
        process=None
        def start(self):
            self.process=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(port)],
                cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            wait_until(lambda:client.get('/api/health').status_code==200)
        def kill(self):
            self.process.kill();self.process.wait(timeout=5)
    svc=Service();svc.client=client;svc.start()
    yield svc
    if svc.process.poll() is None:svc.kill()
    client.close()


def launch(svc,fault='none'):
    req={'id':'test-'+uuid.uuid4().hex,'snapshot':{'chapter':1,'checkpoint':70,'fuel':30,'failures':3},'fault':fault}
    r=svc.client.post('/api/runs',json=req);assert r.status_code==200,r.text
    return req


def state(svc,id):
    r=svc.client.get('/api/runs/'+id);assert r.status_code==200,r.text
    return r.json()


def test_hard_kill_in_activity_then_human_wait_recovery(service):
    svc=service;req=launch(svc,'slow');id=req['id']
    wait_until(lambda:state(svc,id).get('attempts',{}).get('director')==1)
    before=state(svc,id);boot=svc.client.get('/api/health').json()['boot_id']
    assert before['done']==['memory']
    svc.kill();svc.start()
    assert svc.client.get('/api/health').json()['boot_id']!=boot
    wait_until(lambda:state(svc,id)['stage']=='approval')
    paused=state(svc,id)
    assert paused['attempts']['memory']==1
    assert paused['attempts']['director']==2
    assert paused['attempts']['review']==1
    # Human approval may wait through a second process death.
    svc.kill();svc.start()
    again=state(svc,id)
    assert again['stage']=='approval'
    assert again['challenge']==paused['challenge']
    assert again['attempts']==paused['attempts']
    for _ in range(2):
        assert svc.client.post(f'/api/runs/{id}/decision',json={'approved':True}).status_code==200
    wait_until(lambda:state(svc,id)['stage']=='completed')
    final=state(svc,id)
    assert final['attempts']['commit']==1
    assert final['receipt']['id']==id+':accepted'
    assert svc.client.post('/api/runs',json=req).json()['receipt']==final['receipt']
    assert svc.client.post(f'/api/runs/{id}/decision',json={'approved':True}).json()['receipt']==final['receipt']


def test_timeout_retry_decline_and_access_isolation(service):
    req=launch(service,'timeout_once');id=req['id']
    wait_until(lambda:state(service,id)['stage']=='approval')
    run=state(service,id)
    assert run['attempts']['director']==2 and run['attempts']['memory']==1
    assert any('TimeoutError' in e for e in run['events'])
    assert service.client.get('/api/runs/'+id,headers={'X-Journey-Token':'b'*40}).status_code==404
    altered={**req,'fault':'none'}
    assert service.client.post('/api/runs',json=altered).status_code==409
    assert service.client.post(f'/api/runs/{id}/decision',json={'approved':False}).json()['stage']=='declined'
    assert 'receipt' not in state(service,id)
    assert service.client.post('/api/runs',json=req,headers={'Origin':'https://other.invalid'}).status_code==403
    assert service.client.post('/api/demo/crash').status_code==403


def test_invalid_input(service):
    assert service.client.post('/api/runs',json={'id':'../bad'}).status_code==422
    assert service.client.post('/api/runs',json={'id':'valid-id','snapshot':{'fuel':101}}).status_code==422
