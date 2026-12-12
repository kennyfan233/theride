# Suggested demo: about two minutes

This is a suggested pacing, not a verified event video-length limit.

## 0:00–0:20 — The game
Show the title, a short playable section and the chapter menu.

“Rollercoaster Rider — A Bipolar’s Life is an interactive game about changing energy, support and finding your own pace. Its mechanics are fictional metaphors. Our hackathon contribution is a durable station-director workflow that can finish even when its worker stops.”

## 0:20–0:40 — Start the workflow
Exit game fullscreen. Show the Journey director and Interruption Lab. Choose Slow generation, then Start a director run. Keep the Run ID and completed memory step readable.

“The director recalls journey memory, prepares and reviews a challenge, waits for the player, then records a reward. This verified demo uses scripted generation. Diagrid preserves the workflow; Neo4j stores journey memory.”

## 0:40–1:20 — Interrupt and recover
Click Crash worker while the director is running, after memory completes. Show disconnection. Restart START-DEMO.command in a prepared terminal; do not expose .env. Keep the same browser tab. Do not create another run.

“We are stopping the worker mid-run. After restarting the same app, this is the same run ID. The completed memory step is preserved, and the unfinished workflow continues.”

## 1:20–1:45 — Human decision and completion
Show the pending proposal, approve it, then show Completed and the receipt. If time permits, demonstrate a second restart while awaiting approval or a timeout retry in a separate run.

“The player's decision can wait. When approved, the workflow commits one stable receipt in Neo4j. Repeating a commit does not create a second receipt.”

## 1:45–2:00 — Close
Show chapter memory and the ending share card briefly.

“The game remembers its local checkpoint, and the Diagrid director remembers its execution. A game that remembers, with a workflow that finishes what it started.”

## Recording checklist

- Record in English, at readable resolution. Keep music low under narration.
- Enable Do Not Disturb manually; the Safari subscription notification seen earlier is unrelated to the game.
- Start the server and rehearse once before recording. Prepare the restart command in advance.
- Keep crash → restart → same Run ID → completion in one continuous take. Label any cut or speed-up honestly.
- Do not show credentials, .env, account billing, or unrelated personal tabs.
- Browser saving is not Diagrid recovery. Explicitly show the backend workflow resuming.
- Do not claim live CrewAI/Nasiko inference: it has not been verified.
- Do not clear browser storage; it contains checkpoints and the run reference.
- Do not publish the demo-control endpoint with crash controls enabled.

## Submission page observed

December 11, 2026 at approximately 3:49 PM PST: deadline December 11, 2026, 4:30 PM PST. Page requires project name, README, Git remote, then saving and selecting a video before Submit for Judging becomes available. The Git remote was required and blocked saving. The marketing/email consent was left unchecked.
