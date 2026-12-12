# Rollercoaster Rider — A Bipolar’s Life

Rollercoaster Rider is a four-chapter bipolar experience game with a durable checkpoint workflow. A station director recalls past choices, proposes a bounded challenge, waits for the player's decision, and records an idempotent reward receipt.

The demonstration deliberately terminates the worker during execution. Diagrid preserves the workflow, and the restarted worker continues the same run. Neo4j remembers accepted challenges and prevents duplicate receipt records.

## Demonstrated integrations

- **Diagrid:** real cloud workflow, activities, retries, durable timer and external approval event. Crash/restart verified.
- **Neo4j Aura:** real journey memory and idempotent receipt writes verified.
- **CrewAI:** director/reviewer integration implemented; the submitted stable demo uses explicitly labeled scripted challenges. Live model inference is not claimed.
- **Nasiko:** account connected and experimental relay deployment tested; end-to-end model calls are not verified and are excluded from the stable demo.

## Recovery evidence

Workflow: `cloud-check-99c4b6c20bc1`.
Before interruption: memory completed, director running. After the application exited with code 137 and restarted, the same workflow reached approval, then completed with a Neo4j receipt.

See `DIAGRID-VERIFIED.json`, `DIAGRID-CLOUD-RECORD.json`, `NEO4J-VERIFIED.json` and `VALIDATION.md`.

## Demo

Run `START-DEMO.command` on the configured laptop. Open http://127.0.0.1:8001. Follow `DEMO-EN.md`. The ZIP contains source and evidence, not credentials. The original workers.dev website is not the durable-service deployment.

## Uninterrupted play

Station challenges are opt-in. Waiting for workflow approval never pauses the game or opens an overlay. Players can read the optional bipolar-disorder education panel at their own pace. Game mechanics are metaphors, not clinical simulations. Education reference: https://www.nimh.nih.gov/health/publications/bipolar-disorder

## Game ending and challenge fit
The shore avoidance sequence leads directly to the grass, interactive seated meditation, stairs and mountain path. Yellow objects restore lightness; black bubbles can be avoided. The final door opens a warm-sun share card with the message “Congratulations on another day, Rollercoaster Rider.” Players can replay, share or return home. Browser checkpoints preserve game progress; the Diagrid director workflow separately demonstrates worker crash recovery, delayed approval and idempotent Neo4j receipts.
