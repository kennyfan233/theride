"""Single-worker SQLite rehearsal engine. NOT Diagrid; clearly labeled in UI/API."""
import json
import os
import sqlite3
import threading
import time
from pathlib import Path
from . import providers


class PreviewEngine:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        with self.db() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, body TEXT NOT NULL)')
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def db(self):
        return sqlite3.connect(self.path, timeout=15)

    def get(self, id):
        with self.db() as db:
            row = db.execute('SELECT body FROM runs WHERE id=?', (id,)).fetchone()
        return json.loads(row[0]) if row else None

    def save(self, run):
        with self.db() as db:
            db.execute('UPDATE runs SET body=? WHERE id=?',
                       (json.dumps(run), run['id']))

    def start(self, data):
        with self.lock:
            old = self.get(data['id'])
            if old:
                return old
            run = {'id': data['id'], 'input': data, 'stage': 'memory', 'done': [],
                   'challenge': None, 'events': [], 'attempts': {}, 'created': time.time()}
            with self.db() as db:
                db.execute('INSERT INTO runs VALUES (?,?)', (data['id'], json.dumps(run)))
            return run

    def decision(self, id, approved):
        with self.lock:
            run = self.get(id)
            if run['stage'] != 'approval':
                return run
            run['done'].append('approval')
            run['stage'] = 'commit' if approved else 'declined'
            self.save(run)
            return run

    def loop(self):
        while not self.stop_event.wait(.15):
            with self.db() as db:
                ids = [r[0] for r in db.execute('SELECT id FROM runs')]
            for id in ids:
                if self.stop_event.is_set():
                    return
                self.advance(id)

    def advance(self, id):
        with self.lock:
            run = self.get(id)
            stage = run['stage']
            if stage not in ('memory', 'director', 'review', 'commit'):
                return
            if time.time() < run.get('retry_at', 0):
                return
            run['attempts'][stage] = run['attempts'].get(stage, 0) + 1
            run['events'].append(f'{stage}: attempt {run["attempts"][stage]}')
            self.save(run)  # Persist attempt BEFORE executing a tool; kill can happen next.
        try:
            if (stage == 'director' and run['input']['fault'] == 'timeout_once'
                    and run['attempts'][stage] == 1):
                raise TimeoutError('Injected tool timeout')
            data = {**run['input'], 'memory': run.get('memory'), 'challenge': run['challenge']}
            result = getattr(providers, stage)(data)
            with self.lock:
                if stage == 'memory':
                    run['memory'] = result
                    # Real local journey history, not fabricated Neo4j results.
                    with self.db() as db:
                        previous = [json.loads(r[0]) for r in db.execute('SELECT body FROM runs')]
                    if not providers.graph_enabled():
                        run['memory']['previous'] = [r['challenge'] for r in previous
                            if r['stage'] == 'completed' and r['input']['owner'] == data['owner']][-5:]
                elif stage in ('director', 'review'):
                    run['challenge'] = result
                elif stage == 'commit':
                    run['receipt'] = result
                run['done'].append(stage)
                run['stage'] = {'memory': 'director', 'director': 'review',
                                'review': 'approval', 'commit': 'completed'}[stage]
                run['events'].append(f'{stage}: result persisted')
                run.pop('retry_at', None)
                self.save(run)
        except Exception as exc:
            with self.lock:
                run['events'].append(f'{stage}: {type(exc).__name__}')
                if run['attempts'][stage] >= 3:
                    run['stage'] = 'failed'
                    run['error'] = 'Step failed after 3 attempts. See worker logs.'
                else:
                    run['retry_at'] = time.time() + 2 ** run['attempts'][stage]
                self.save(run)

    def close(self):
        self.stop_event.set()
        self.thread.join(timeout=1)
