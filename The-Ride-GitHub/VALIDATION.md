# Verification record — December 11, 2026

## Real cloud recovery

`cloud-check-99c4b6c20bc1` ran on Diagrid project/app `the-ride` with real Neo4j Aura and scripted challenges.

- Before crash: director running, memory complete.
- Application exited with code 137.
- Restarted with the same cloud project and app ID.
- Same workflow resumed to approval, retaining completed steps.
- Approval completed the run and wrote its stable receipt to Neo4j.

Evidence: `DIAGRID-VERIFIED.json` and `DIAGRID-CLOUD-RECORD.json`.

## Neo4j

Real connectivity, unique constraints, journey write and memory read passed. Two commits of the same run produced one receipt. Evidence: `NEO4J-VERIFIED.json`.

## Automated and browser checks

Six tests passed after independent provider configuration was added. They cover real local HTTP subprocess kills during generation and approval, preserved completed activities, duplicate run/approval handling, timeout retry, rejection, owner isolation, same-origin protection, and Dapr SDK registration/control flow.

Browser rehearsal: worker exited 137 and recovered; fuel changed from 85% to 93%. Refresh and Continue Journey retained 93% without adding the reward again. English dashboard was visually checked. The embedded game defaults to English and retains a language toggle.

A MutationObserver exception appeared in automation logs during a browser reload. Its source was not confirmed; page error listeners did not capture it. A missing-body guard was added to the translation observer. The observation did not prevent recovery or reward persistence, but is not claimed fully resolved.

## Still pending

Real CrewAI/Nasiko inference and end-to-end recovery with model calls; public production deployment. A stateless Nasiko relay deployed successfully, but returned no usable model completion, so it is excluded from this release. Configuration alone is not evidence of successful service usage.

## Gameplay correction

Removed workflow-triggered pause messages and the receiving pause handler. Approval stays in the sidebar and no longer opens the game pause overlay. Automatic station challenges default off. Manual player pause remains available. Added an optional NIMH-sourced education panel and English bipolar-disorder awareness positioning.

## Chapter-three gameplay update

Added start instructions, a live balance meter, a three-reminder timer and touch controls. F gate opening now tolerates a stale held-key state; nearby gates also accept pointer interaction. F clears a nearby first-chapter fence for eight energy.

Added saved narrative progression: optional extra-medicine branch, shore lane avoidance, slide, submersion, climbing, a circular pointer meditation gesture, sunrise and a short fourth-chapter walk. Normal reminder completion can proceed ashore without the extra-medicine branch.

`node tests/game-flow.test.cjs` passed: all phase transitions, reminders, optional branch, save restoration, gesture completion and repeated F gate input. JavaScript syntax checks passed. These new scenes have not yet been visually verified in a browser; local browser automation is unavailable.

## Chapter instructions and support pickups

Expanded chapter-two puzzle instructions and chapter-three icon explanations. Added a collapsible context guide that never pauses play. Added yellow barbell pickups; all yellow pickups grant eight seconds of faster acceleration, higher jumps and stronger balance damping.

## Restart controls

Added Restart chapter to the top-right controls for all four chapters. Restart resets only the current chapter and retains chapter unlocks. All positive yellow life objects, including the barbell, letter, learning, work and daily-care icons, apply the same eight-second lightness effect.

## Instruction readability

Replaced long chapter introductions with three icon cards. Puzzle goals and icon legends are collapsed by default. In-play help is a small, player-opened button; touch controls retain only two compact control lines. Syntax and gameplay regression checks pass; visual browser verification remains unavailable.

## Gate keyboard regression

F now dispatches even when a range input (volume slider) retains focus. Text entry stays unaffected. Added a near-gate button and a versioned iframe URL. Tested range/button/canvas F events and actual gate state changes; browser visual confirmation remains pending.

## Removed scheduled medication

Removed day/night dosing timers, reminder sounds, counters, and the three-dose progression requirement. Old saves waiting in the routine phase migrate directly to the shore choice. The optional extra-medicine story branch remains, separate from progression.

## Quiet-room controls

The quiet-room scene previously accepted only pointer destinations. Added arrow-key movement, shared touch-arrow input, boundary clamping, and visible movement/collection instructions. Room input no longer triggers the optional medicine branch.

## Quiet fourth-chapter finale

Changed gate reach to match the visible forward scene (up to 700 world units), with a single-press regression from 550 units away. Held-key repeat cannot advance multiple story screens.

Chapter four now opens with icon cards, rests on grass, uses a seated circle gesture without a timer, follows an up/down/new-staircase path, and ends at a door. It contains support pickups and dismissible negative-thought bubbles, with no pursuer. The finale displays a supportive message. State transitions, stair geometry and gate input pass deterministic tests; visual browser verification remains pending.

## Chapter memory

Added home-screen chapter selection, in-game Chapters button and Continue last journey. Local saves run every two seconds and on leaving the page. Tested chapter-four unlock, last-played persistence and independent chapter-three/four checkpoint records. Existing chapter-one/two saves remain in use.

## Shore icon hazards

Replaced text blocks with drawn bottle and question-mark pill icons. Added denser alternating obstacle sections with an open lane at every row. Unknown-pill contact triggers temporary ghost images or slower heavy steps; bottle contact creates temporary gait sway and a fluctuating emotion display. Effects expire, do not reverse controls, and respect reduced-motion mode. Regression checks cover expiry, repeat-collision protection, slower movement and passable layouts.

## Click-to-open gates

Boat gates now use the visible Open gate icon/button. Removed sailing F-key activation and labels; other chapters retain F actions. The button calls the existing gate action directly and focuses the game after opening.

## Removed shore choice page

Removed the Step ashore / Take extra medicine screen and its E action. Finishing the sailing route enters the shore automatically. Old saves in choice/routine states migrate to shore and clear stale messages; unknown-pill obstacle effects remain.
