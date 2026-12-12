# The Ride — a game that remembers

A Bipolar’s Life with durable journey memory. Gameplay continues while the optional workflow waits for your decision.

## 90-second demo

1. Start a director run with **Slow generation**.
2. After memory completes, click **Crash worker**.
3. Restart the same launch command. The run ID stays the same; completed work is preserved.
4. Wait for the proposal. Restart again before approving: the proposal still waits.
5. Click **Ready. Let’s continue**. One Neo4j receipt records the choice and the game receives its supply reward.
6. Start another run with **One tool timeout** to show automatic retry.

## Integration status

- Neo4j Aura: real schema creation, write/read, memory lookup and idempotency verified. Two commits produced one receipt.
- Diagrid: real cloud crash/restart verified. Run cloud-check-99c4b6c20bc1 resumed from director to approval and completed.
- CrewAI: implemented and SDK validated; live model inference still pending.
- Nasiko: CLI signed in; experimental deployment tested, but model dispatch is not verified and is excluded from this demo.

Scripted challenge generation is labeled honestly. Do not claim all four services are live.
