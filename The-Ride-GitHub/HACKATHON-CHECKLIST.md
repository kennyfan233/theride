# Hackathon requirement check

Basis: event description and sponsor screenshot supplied by the user. The authenticated event dashboard could not be fetched independently; additional submission fields or judging rules are not confirmed.

| Requirement in supplied description | Project implementation | Evidence / status |
|---|---|---|
| Build an agent or workflow | Station director: recall, propose, review, player decision, commit | Implemented workflow; stable demo uses scripted generation |
| Make it durable with Diagrid | Dapr Workflow on Diagrid Cloud | DIAGRID-VERIFIED.json and DIAGRID-CLOUD-RECORD.json |
| Interrupt mid-run | Worker terminated while director was running | Memory completed before interruption |
| Show recovery and completion | Same workflow ID resumed to approval, then completed | cloud-check-99c4b6c20bc1 |
| Bring a use case | Four-chapter game with optional durable station challenges | Game remains playable during approval |
| Sponsor tooling | Diagrid + Neo4j verified | Neo4j duplicate commits produce one receipt |

## Scope that must be stated accurately

Browser storage preserves player checkpoints. Diagrid preserves the station-director workflow; these are separate mechanisms. Do not describe browser localStorage as Diagrid recovery.

CrewAI integration exists, but real model inference is not verified. Nasiko sign-in and experimental deployment are not proof of working agent inference; Nasiko is excluded from the stable demo. The supplied text does not say all four sponsor tools are mandatory. No claim is made about additional dashboard-only scoring criteria.

## Required presentation

1. Play briefly and show a saved checkpoint.
2. Start a director run with Slow generation.
3. Note the run ID and completed memory activity. Crash the worker.
4. Restart START-DEMO.command; show the same run resumes.
5. Approve, show completion and one Neo4j receipt. Export run evidence.
6. Explain that generation in this verified demo is scripted.

Public deployment and competition submission are not completed. The local URL works only on the configured laptop. Confirm required repository, video and submission fields in the event dashboard before submitting.

## Dashboard verified in Chrome
Submission deadline: December 11, 2026, 4:30 PM PST. Project name, README and Git remote are required. Save the project, choose a video, then submit. Project description and pre-existing-code disclosure are filled in the browser; saving is blocked by the missing Git remote. Diagrid and Neo4j are selected; unverified sponsor integrations are not claimed. No final submission has occurred.
