# Rollercoaster Rider — A Bipolar’s Life

**A bipolar experience game with a durable journey director.**

An English-first, four-chapter game about life with bipolar disorder with a durable station director. Drive a rollercoaster, continue on foot, and travel across water. At a checkpoint, the director reads journey memory, proposes a playable challenge, waits for your approval, and records one reward receipt.

## Integration status

| Integration | Status |
| --- | --- |
| Diagrid / Dapr Workflow | Real cloud workflow recovered after the application process was killed; the same run reached approval and completed. |
| Neo4j Aura | Real schema, memory reads and writes verified. Repeated commits produced one receipt. |
| CrewAI | Director and reviewer implemented as separate activities; SDK validation passed. Real inference is not verified; the stable demo uses scripted challenges. |
| Nasiko | Account/CLI connected. Experimental relay deployed, but end-to-end model calls did not pass; excluded from the stable demo. |

See [VALIDATION.md](VALIDATION.md), [Diagrid recovery evidence](DIAGRID-VERIFIED.json), and [Neo4j evidence](NEO4J-VERIFIED.json). The recorded cloud recovery used **scripted challenges** with real Diagrid and Neo4j; it is not evidence of a model call.

## Start the configured local demo

On the prepared laptop, double-click `START-DEMO.command`, then open http://127.0.0.1:8001. After clicking Crash worker, run the same launcher again. Local credentials are intentionally excluded from the downloadable ZIP.

## Run without accounts

Python 3.12 or 3.13, macOS/Linux:

```sh
sh scripts/preview.sh
```

Open http://127.0.0.1:8000. This clearly labeled SQLite rehearsal uses scripted challenges and local memory. After a crash, run the same command again. Keep one worker and the same `.data/preview.sqlite3` file.

## Connect Diagrid and Neo4j

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
npm install -g @diagrid/cli
diagrid login
```

Edit `.env` locally; never put credentials into the frontend or commit them:

```dotenv
ENGINE=diagrid
PROVIDERS=preview
MEMORY_PROVIDER=neo4j
MODEL_PROVIDER=preview
NEO4J_URI=neo4j+s://YOUR-INSTANCE.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=YOUR-PASSWORD
NEO4J_DATABASE=YOUR-DATABASE-NAME
```

Use the database name supplied by Aura; it is not always `neo4j`.

```sh
.venv/bin/python scripts/preflight.py
diagrid dev run -f workflow.yaml --project the-ride --approve
```

Diagrid injects Dapr endpoint credentials. Restart with the **same project, app ID `the-ride`, workflow ID and compatible workflow code**. The Python application must remain running for activities to execute; Diagrid preserves progress while it is down.

## Direct CrewAI model connection

Set `MODEL_PROVIDER=crewai` and configure `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `LLM_MODEL` in `.env`. The default model is `openai/gpt-4o-mini`; use a model available to your provider. The director and reviewer run separately, allowing completed director output to survive a later interruption. Live failures do not silently fall back to scripted content.

Nasiko model routing remains experimental and is excluded from this release. Its gateway requires agent identity and a valid attributed flow. Setting a gateway URL alone does not establish a working integration.

## Demonstrate recovery

1. Start a director run with **Slow generation**.
2. After memory completes, click **Crash worker**. This exits the real process with code 137.
3. Restart the same command. The same run resumes and presents its proposal.
4. Restart while waiting for approval; the proposal remains waiting.
5. Approve. A stable receipt records the choice and supplies the current game checkpoint.
6. Try **One tool timeout** to demonstrate a recorded failure, durable timer and retry.
7. Download the execution record. Inspect the same workflow in the Diagrid console.

[English presentation script](DEMO-EN.md).

## Implementation

- `app/workflow.py`: Dapr activities, retry policy, durable timer and external approval event. No network calls or ordinary sleeps inside the orchestrator.
- `app/providers.py`: CrewAI director/reviewer and parameterized Neo4j graph operations.
- `app/preview.py`: single-process SQLite rehearsal with real process-restart tests.
- `web/game.html`: original game plus same-origin checkpoint and reward bridge.
- `web/app.js`: persistent run ID, reconnect, approval and evidence export.

Neo4j stores Rider → Journey → Challenge, with Journey → Receipt. Unique constraints and transactional MERGE protect receipt creation from retries. The browser applies a stable receipt only once at its matching checkpoint.

## Verification

```sh
.venv/bin/pip install pytest
.venv/bin/python -m pytest tests -q
```

Tests cover hard process termination, recovery during generation and approval, idempotency, timeout retry, rejection, task ownership and cross-origin mutation protection.

## Scope and limits

The original workers.dev deployment remains unchanged. This version includes a Python service and cannot gain cloud durability by uploading HTML alone. For a public deployment, disable `ENABLE_DEMO_CONTROLS`, use HTTPS and add production authentication, quotas and rate limits.

Diagrid persists workflow progress; the original game's physical position is still browser-local. Unfinished activities may run again, including a model request, so inference is not exactly-once. SQLite rehearsal supports one process only. Docker and public production deployment have not yet been verified.

## Source provenance

Based on the newer local `2026-09-14/wo/dist/index.html`, SHA-256 `a0ecee6789b6e91d0ece3a6badd7356262914eec5c731845884c813819d8ac5c`. The original source and live snapshot are preserved in the adjacent `theride-source` folder.

Official references: [Diagrid](https://docs.diagrid.io/getting-started/local-installation/), [CrewAI](https://docs.crewai.com/en/concepts/crews), [Neo4j](https://neo4j.com/docs/python-manual/current/), [Nasiko](https://docs.nasiko.com/quickstart-deploy).

## Uninterrupted play

Station challenges are opt-in. Waiting for workflow approval never pauses the game or opens an overlay. Players can read the optional bipolar-disorder education panel at their own pace. Game mechanics are metaphors, not clinical simulations. Education reference: https://www.nimh.nih.gov/health/publications/bipolar-disorder

## Gameplay controls

Open Controls ⌘ at bottom-right for touch buttons. The top-left bar is energy; diamonds replenish it. Keep the Balance marker centered with left/right. Space jumps fences; F clears a nearby fence for eight energy. In the boat, click the Open gate icon to open a nearby gate.

Chapter three continues from sailing to a shore route with alcohol, unknown-pill and conflict obstacles, then directly to chapter four. Chapter four includes instruction cards, grass rest, interactive seated meditation, stairs and a mountain path. Follow the on-screen controls to move and jump. Yellow pickups grant lightness; black bubbles can be avoided or dismissed. Chapter four has no pursuer.

Along the final path, daylight changes to night. Capsule pickups affect the rider’s mood and body width; barbell pickups reduce body width. These are this fictional character’s visual game mechanics, not a universal account of medication effects. Entering the final door reveals a warm sun and a short message. Players can replay, return home or save a share image.

Gameplay regression check: `node tests/game-flow.test.cjs`.

## Chapter selection and browser memory

The home screen lists all four chapters; unlocked chapters can be selected to resume. Chapters ▦ in the top-right returns to this selection. Continue last journey restores the last-played chapter. Unlocks, completion badges and separate chapter-three/four story checkpoints are stored in this browser; clearing site data removes this local memory.
