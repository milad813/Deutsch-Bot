# Deutsch-Bot implementation roadmap for DeepSeek

## Assignment

Act as the implementing engineer in the existing Django repository. Read this entire file before editing. Implement the phases below in order, starting with a regression test. Make working changes, run checks, and keep a short handoff log after each phase. A plan alone does not complete this assignment. If a context window ends, resume from the log and the actual diff. Do not mark later phases complete because the pilot works.

The owner is a Persian-speaking German learner who wants to study entirely on a phone. Preserve A1, A2 and B1, all 36 lessons and the entire vocabulary inventory. The primary outcome is useful comprehension and appropriate choices in unfamiliar situations after a delay. A learner may choose to practice speaking or writing separately.

### Owner constraints

- Every required learning action must work with taps. No keyboard, microphone, recording permission, AI key, desktop, drag gesture or manual text entry may be required to progress. Include onboarding after sign-in, placement, review, recovery, lesson checkpoints and course completion. Keep optional free writing, speaking and formal mock exams available separately with accurate labels. Never silently change what a mock exam measures.
- Prefer four visible choices whenever there are four defensible alternatives. Aim for 90–100% four-option scored items across a lesson. The remainder may use tap-to-order with undo, reset and an equivalent four-option alternative. A fully four-option path must remain possible. Do not force a 10% quota. Teaching cards, audio controls and optional self-reflection are outside this ratio.
- Persian explanations and navigation, natural German examples, RTL interface, isolated LTR German spans. Preserve Persian numerals where used. No compulsory countdowns. The learner can pause and resume.
- Keep Django templates, vanilla JS, existing API/HTML fallback, PostgreSQL, FSRS, published revisions, attempt history and existing offline practice capabilities. Avoid a framework rewrite. Do not remove prior content, reset progress, modify production, publish, push, or delete local work as part of this assignment.

### Starting evidence to recheck

The reviewed local tree was based on commit 5af3a21 with substantial tracked and untracked work. It included new round sync, placement acceptance, missions and summary navigation. Inspect git status, diff, untracked files and current settings first. Do not reset, stash, clean or overwrite the owner's work. Use an isolated test database. Keep secrets, private media and book packs out of Git and logs.

Read README.md, docs/DEUTSCH_WEBAPP_REBUILD_SPEC.fa.md sections 1, 9–12 and 16, docs/ARCHITECTURE.md, docs/adr and the current tests. Follow the mobile constraints above where earlier plans require typing. Recheck paths against the working tree.

| Question | Start here |
|---|---|
| Why is a lesson complete? | apps/learning/a1_course.py, especially progress, quiz_history, _word_target, _quiz_plan, _vocabulary_path_plan and _review_plan |
| Who acts on that decision? | apps/curriculum/views.py, selectors.py, a1_views.py, apps/learning/summary_navigation.py, templates/curriculum/_a1_path.html, _a1_lesson.html, _today_body.html |
| How are attempts applied? | apps/learning/services.py, completion.py, snapshots.py, vocabulary_round.py, apps/exercises/grading.py, apps/reviews/ |
| How are questions presented? | apps/learning/a1_questions.py, sequencing.py, apps/api/session_views.py, templates/learning/partials/, static/js/app.js |
| Where do other learning paths live? | apps/learning/tutor.py, study_goals.py, review_items.py, metrics.py, exam.py, apps/speaking/missions.py, apps/placement/services.py |
| Where does content originate? | data/starten*Final.csv, apps/content/management/commands/import_vocabulary_csv.py, apps/curriculum/content/, content_packs/, seed_tutor_pack and content_coverage commands |

The A1-named engine currently serves multiple levels. Do not assume a change there is A1-only. Treat the following as reproducible baselines, not permanent constants.

- In a local A1 lesson 1 fixture, 192 deliberately wrong submissions left 64/64 words needing review, 0 independent correct, 4/4 grammar topics completed, done=True and lesson 2 recommended by Today.
- The current map labels latest unassisted quiz successes as learned words. The repair flow can update those same quiz results. Some multiple-choice variants are recorded as production. The retention function in metrics.py returned None. Separate goal review cards already exist. Inspect both before adding any scheduling.
- Full vocabulary training assigns six variants per word. With 831 A1, 1,023 A2 and 1,735 B1 entries this creates 21,534 base questions before retries or reviews. B1 lesson 1 alone has 277 entries. Preserve access to every entry without making every one a prerequisite.
- The local strict self-study coverage audit reported 0 missing strings in A1, 316 in A2 and 235 in B1, all B1 gaps in lesson 1. The audit searches normalized activity payload text. It can miss inflections and exercise fields, and a string match cannot establish instruction or learning. Rerun before drawing conclusions.

## Phase 0 — Establish a failing example and protect existing behavior

1. Inventory all readers and writers of study.done, completed, independent, tested, grammar_done, quiz flags, lesson and exam availability, accepted placement and next actions. Trace one ordinary attempt and one offline batch to the database. Record which parts are shared by all levels.
2. In tests/test_a1_course.py or an adjacent integration module reuse the real a1_lessons, user and client fixtures and choose helper. For lesson 1 run each main grammar topic and enough vocabulary quizzes to cover every word. Observe teaching cards, submit a wrong published option for each exercise including repairs, advance feedback and finish through services. Bound loops and fail on unexpected states. Do not update result rows directly in this end-to-end test.
3. Assert that coverage is complete, all words need review, no objective is achieved, the map makes no completion claim, Today and the summary offer recovery, and exam eligibility is not granted by failed coverage. Use the actual number of entries and topics. The historical 192 count is diagnostic only. Check both rendered Persian copy and structured state. Keep a small deterministic fixture for fast policy tests.
4. Capture baseline tests, query counts for Today and the map, and screenshots at 360×800 and 390×844 if browser tooling is available. Record unavailable checks honestly. Separate pre-existing failures from changes introduced here.

**Exit** — demonstrate the original failure, identify its consumers and preserve the regression test for Phase 1. If already fixed, show proof and continue.

## Phase 1 — Separate activity, achievement and retention

Implement a single course progress service with pure policy functions and a batched database adapter. Suggested location is apps/learning/course_progress.py. Keep a1_course.progress as a compatibility adapter while migrating readers. Store the policy version and make time injectable for tests.

### Evidence contract

Reuse immutable attempts and presentation/revision identifiers. Add missing metadata through an additive migration or versioned payload. Document where each field comes from. At minimum resolve learner, course, lesson, scoped objective, sense/phrase or grammar target, skill, response mode, item family, context, revision, presentation, result, help, attempt sequence, activity purpose, timestamps and delivery mode. Never take correctness, target identity, eligibility or elapsed days from the client.

- Keep separate dimensions for coverage, recent performance, delayed evidence and review due. Preserve completed session records even when performance is poor.
- A four-option answer can demonstrate recognition, listening comprehension, grammar discrimination or situational judgment. Tap-order demonstrates constrained construction. Neither proves spontaneous speaking, free writing or unaided word production. Preserve old FSRS identities and history during migration. Map legacy directions explicitly instead of globally renaming production cards or scheduling duplicates.
- Record assisted, revealed, skipped, unavailable, retry, self-reported and unassisted first responses separately. Wrong first answers count as failures. Reveals and skips cannot earn success. Keep their counts visible so skipping difficult items cannot produce a pass. Immediate repairs may resolve practice tasks but cannot replace the original checkpoint result.
- Deduplicate by stable presentation/attempt identity. Shuffling options, revising punctuation or changing the same prompt's ID does not create a new context. Use authored family and context IDs. Old rows with insufficient provenance remain historical coverage with unknown mastery. Never infer delayed retention from old totals.
- Do not let one successful translation mark every skill for the word as learned. Distinguish German-to-Persian recognition, contextual choice, comprehension and constrained sentence work.

### Initial policy to implement and calibrate

These are configurable pilot defaults, not scientifically validated cutoffs or owner mandates. Put them in one versioned policy, test boundaries and log the evidence behind decisions.

| State | Initial rule | Interface implication |
|---|---|---|
| Seen | A teaching interaction was confirmed | Show coverage only |
| Practicing | Evidence exists but the objective has insufficient qualifying success | Offer a targeted activity |
| Demonstrated | At least 3 correct first responses in a completed 4-item objective checkpoint, covering at least 2 distinct successful contexts and a correct unseen transfer item | Show the specific demonstrated skill |
| Due for review | Existing scheduler says due or a delayed probe is pending | Show review separately from historical achievement |
| Retained at a given interval | Correct eligible first response on an unseen delayed probe for that objective | Show the interval and sample size |
| Needs support | Failed checkpoint or latest eligible delayed failure | Offer a brief explanation and fresh practice |

Define a checkpoint before displaying its items. Require all four responses and a fixed denominator. If an inaccessible item needs replacement, use an equivalent item and preserve the original unavailable event. If valid evidence cannot be collected, mark that skill unassessed. Do not block unrelated progress. A new checkpoint after remediation must use genuinely fresh items. No best-of-unlimited-retries score.

A lesson checkpoint is achieved when all designated core objectives are demonstrated, including one contextual communication decision. Optional vocabulary, speaking and delayed probes do not block access to the next lesson. Show checkpoint achievement and current review needs together. A delayed failure opens recovery without erasing history or locking previously available lessons. Distinguish manual navigation from a recommendation. Never award completion merely for visiting every screen.

For lessons without authored checkpoints, show legacy coverage and review needs explicitly. Do not declare mastery or require an unavailable checkpoint. Preserve existing explicit exam access and archive rights. Make practice exams independently reachable where intended. Separate eligibility to practice from evidence of readiness. Cover both nightly and course-mode branches in starten_exam_available.

**Exit** — Phase 0 passes. Add tests for all wrong, mixed, assisted-only, skip/reveal, immediate repair, success on repeated contexts, missing evidence, 2/4 vs 3/4, full success, delayed failure, switched level and previously unlocked accounts. No invented percentages or irreversible progress loss.

## Phase 2 — Build one complete mobile pilot, A1 lesson 1

Use the real lesson identified by course and unit order. Check actual slugs, seeded objectives and existing content before binding. Keep a feature flag per course and lesson. Implement the whole learning loop from Today through delayed review for this pilot before bulk conversion.

### Lesson brief

Situation: meeting a new classmate. Core objectives: identify name and place of residence in a short introduction, select an appropriate question and reply, and distinguish residence from origin in a new exchange. Optional extension: express an interest. Label the outcome as understanding and choosing introductions. Offer the existing personal introduction mission as optional speaking practice.

1. Start with a two- or three-turn encounter. Example: “Hallo, ich bin Mina. Ich komme aus Teheran und wohne jetzt in Köln.” Ask what the learner understood. Give an accessible replay and a separate transcript control.
2. Teach only the patterns needed next, including “Ich heiße …”, “Ich komme aus …”, “Ich wohne in …” and “Woher kommst du?”. Explain in short Persian sentences. Use contrast examples for aus/in and wo/woher. Keep the remaining vocabulary accessible under further practice.
3. Alternate a short explanation with meaningful choices. Start with straightforward distinctions, then change the person, city, intent and sentence structure. Do not show the answer immediately before the checkpoint.
4. Offer optional mental recall with a “نمایش گزینه‌ها” button. Do not impose a timer or record imagined recall as measured evidence. Optionally add a tap-order task with an equivalent choice task.
5. Give a fresh checkpoint for each core objective across short sessions. Reserve independent examples for later probes. Show a short summary of what was practiced, what was demonstrated, and one recommended next step.
6. For errors, show a specific Persian explanation, one contrast and a different practice item after intervening questions. For a failed checkpoint, schedule more support before a different checkpoint. Never repeat a failed loop indefinitely.

### Example authoring cards

**Contextual reading.** “Ich komme aus Wien, aber jetzt wohne ich in Berlin.” Prompt: “این شخص الان کجا زندگی می‌کند؟” Options: “In Wien.” / “In Berlin.” / “In Hamburg.” / “In Bonn.” Correct: “In Berlin.” Feedback for Wien: “وین محل مبدأ اوست. برای محل زندگی فعلی به wohne و jetzt توجه کن.” This is instructional practice. Reserve a different context for transfer.

**Conversation.** A classmate asks “Woher kommst du?” Select an answer about origin. Choices: “Ich wohne in Köln.” / “Ich heiße Sara.” / “Ich komme aus dem Iran.” / “Ich lerne Deutsch.” Correct: “Ich komme aus dem Iran.” Explain why each other response answers a different question.

**Listening.** Play “Ich heiße Paul. Ich komme aus Bonn und wohne jetzt in Mainz.” Ask in Persian which city Paul comes from. Offer four city names. Record transcript use as supported comprehension. On missing audio, offer a reading equivalent that credits reading only. Provide a clear way to return to listening.

**Transfer.** A registration form asks for Wohnort. A new dialogue gives birthplace, current city and course location. Ask which city belongs in that field. Use language already taught or provide a neutral gloss for the form label. Do not reuse the worked example for scoring.

### Authoring quality gates

- Every scored choice item has exactly four distinct normalized options, one defensible answer, a specific objective, intended difficulty, context ID, family ID, purpose, Persian rationale and distractor rationale. Validate after all fallback logic. Never pad with nonsense or use synonymous correct options. If four good choices are unavailable, select another approved item and report the gap.
- Vary correct positions without a predictable cycle. Persist the presented order for refresh and replay. Avoid length, article, typography, translation, image alt text or transcript accidentally giving away the key. Keep accessible equivalents meaningful.
- Verify German articles, plural, cases, separable verbs, word order, register and natural usage. Check Persian meaning in context, not only lexical overlap. Automated lint cannot certify semantic uniqueness. Flag unreviewed content honestly.
- For each pilot objective author enough distinct items for teaching, a complete initial checkpoint, a separate recovery checkpoint and 1-day and 7-day probes. Track actual exposure across paths. If the pool runs out, offer practice and mark evidence insufficient. Never relabel a seen question as fresh.

**Exit** — a new learner can complete the pilot end to end using only four-option responses and navigation taps. A returning learner resumes at the same item. Both a strong learner and a struggling learner get sensible next actions.

## Phase 3 — Adaptive practice and a single next-action policy

Classify every vocabulary entry by lesson role: core for this situation, comprehension support or extension. Keep prior knowledge and difficulty as learner-specific signals. Preserve full dictionary access, existing chapter ordering for lookup, search, manual known/suspended state and an optional comprehensive practice path. Never remove entries to reduce workload.

- Replace the fixed six-encounter rule with evidence-driven selection. Start with 6–10 scored interactions per short round, typically 3–5 new targets, and a visible stopping point. Scale down for repeated misses or a large due queue. A scheduled checkpoint can span rounds while keeping its denominator and attempt order.
- Prioritize overdue weak targets, then the current objective, then new material. Reserve space for progress so review cannot starve the course. Vary skill and context. Leave at least two unrelated interactions between repetitions where feasible. End early when no good alternative exists.
- Correct on a fresh diagnostic? Reduce redundant practice and offer transfer. Wrong? Explain the misconception, contrast it and revisit later. Two repeated misses? Offer a simpler teaching card and defer the next scored check. Cap repairs per round. Do not penalize unavailable audio or exhausted banks.
- Persist the chosen plan and policy version when a round starts. Do not regenerate on refresh, reconnect, double tap or a deployment. Finish legacy sessions under their original contract. Replace tests mandating six encounters with tests for coverage, spacing, adaptation, bounded length and resumption.

Implement one next-action resolver returning action, target, reason, user label and fallback. Today, lesson detail, summary, API and HTML must agree for identical state. Respect selected level and explicit placement. Keep an older open session visible without overriding a new placement choice. Make cross-level review explicit.

Default priority: unresolved sync or resumable current work, short targeted recovery, due review or delayed probe, unfinished core objective, fresh checkpoint, then next recommended lesson. Bound review and recovery. Let the learner override with “ادامه به درس بعد” without recording a pass. At the end of a course distinguish “all activities visited” from “all core checkpoints achieved”. Do not send a learner who accepted a later placement back to lesson 1 without explanation.

**Exit** — test wrong-only, assisted-only, quick success, mixed performance, huge backlog, no due items, no active words, exhausted question pool, level switching, accepted placement, resumed session and last lesson. Compare the same learner across all decision surfaces.

## Phase 4 — Review, retention and reporting

Keep FSRS as the due-date scheduler. Inspect record_practice_result, apply_result, complete_card_attempt and existing 7/30-day milestones. Define one owner for each scheduling event. Do not schedule a card twice when a practice answer is also a probe. Separate measured retention from FSRS predictions.

- Anchor probes to first demonstration of the objective under a policy version. Suggested elapsed windows are [24h, 72h) and [168h, 240h) in UTC. Record first eligible unseen, unassisted response per learner/objective/window and any intervening exposure. Do not present these as controlled forgetting measurements. Mark late or missed probes separately. Test exact boundaries, timezone changes and clock skew.
- For each interval show successes / eligible answered probes, number due, missed, assisted and unavailable. Report insufficient data when the denominator is zero. Keep practice accuracy separate. A repair cannot replace a failed probe. Never infer elapsed time from a client-supplied timestamp alone. Offline answers with uncertain timing can count as practice.
- Map labels should describe evidence, e.g. “واژه‌های تمرین‌شده”, “پاسخ درست بدون راهنما”, “نیازمند مرور”, “سنجش درس انجام شد” and “یادآوری پس از ۷ روز”. Use “پاسخ درست بدون راهنما” for unassisted choices only when the UI makes the choice format clear. Never claim fluent speaking from taps.
- Preserve the difference between recognition, comprehension, constrained construction and self-assessment in all reports. Count each target once per defined denominator. Keep historical activity and explicit suspension separate from demonstrated ability.

**Exit** — freeze time in tests. Show a valid delayed success, a delayed failure followed by a repair, an overdue probe, a duplicate replay and a learner with no data. Verify UI, API and event rows agree.

## Phase 5 — Mobile interface, offline reliability and accessibility

- One primary task in view. Short Persian instructions, legible German line breaks, four full-width tappable rows and consistent feedback. Prefer 48 CSS px touch targets, generous spacing, visible focus, sufficient contrast and text/icons as well as color. Keep actions reachable with one thumb and respect safe areas. No mandatory swipes or hover.
- At 360×800 aim to fit a normal short question and four options without scrolling. Allow vertical scrolling for long passages and large fonts. Never clip or shrink text to force a fit. Test 320×568, 360×800, 390×844, 430×932, landscape and 200% zoom. Verify mixed RTL/LTR punctuation, long German compounds, audio controls and screen-reader labels.
- Reuse the current round package and sync APIs. Bind submitted option IDs to the owned presentation and frozen revision. Replay idempotently and transactionally. Recompute results on the server. Handle duplicate, stale, reordered, cross-user and partial batches, refresh, loss of connectivity, logout and return. Distinguish pending sync from saved achievement. Do not clear unsynced work on a recoverable error or expose it to another account.
- Practice bundles may contain keys for local feedback. Treat these rounds as practice. Keep checkpoint, placement, delayed assessment and mock exam keys out of untrusted pre-answer HTML/JSON and offline caches. If connectivity is required for a scored check, offer to continue offline practice and resume the check later. Preserve existing exam integrity.
- Keep ordinary online form submission usable without JS. Test audio unavailable, transcript use and denied microphone access. Never auto-record. Preserve privacy and deletion controls. Do not require analytics services.

**Exit** — automate an end-to-end tap-only journey in a browser using touch emulation and assert no required editable input gains focus. Test slow connections, double taps and offline recovery. Record which devices were emulated and which were physically tested. An emulator is not physical-device verification.

## Phase 6 — Placement, content reconciliation and expansion

1. Keep placement optional, tap-only, scoped to the chosen course and explicitly advisory. Inspect the current first-eligible-item selection and total-score bands. Use a short balanced blueprint covering vocabulary in context, grammar, reading, situational responses and listening when available. Start with about 10 items and offer a small follow-up for uncertain skills. Sample across the whole course, including late units. Freeze the item set for grading. Never let a weakly sampled skill produce a confident diagnosis.
2. Show a proposed starting lesson, evidence gaps and one targeted refresher. Two equal totals with different weak skills should produce different remediation. Missing audio is unknown. Require explicit acceptance before changing recommendations. Preserve previous work, allow changes and avoid awarding mastery or altering streaks and FSRS from placement.
3. Build a read-only inventory joining course, unit, stable vocabulary/sense IDs, objectives, lesson roles, examples, grammar, scenes, assessment families, audio, missions and published revisions. Report orphaned IDs, spelling variants, duplicated meanings, wrong chapter links, ambiguous options and unavailable media. Check the actual seeded course and the CSV separately. Do not assume pack.json, pack_v2.json and live published revisions are equivalent.
4. Reconcile all 316 reported A2 gaps and 235 B1 gaps if still present. Classify each as genuine omission, inflection, alternative form, wrong source, extension-only or mapping error with evidence. Inspect A2 units 1, 3, 4, 5, 6, 7, 11, 12 and B1 unit 1 first. Check actual exercise prompts and linked content too. Retain the original strict report alongside any improved ID-based audit. Never insert word lists into invisible payloads, weaken checks or drop terms to get a green result.
5. For each of 36 lessons document one communicative outcome, core objectives, essential vocabulary, supporting and extension vocabulary, short encounter, comprehension, grammar in use, contextual decision, recovery, delayed probes and optional mission. Inspect existing tasks before adding duplicates. Reuse strong nightly material in the main route through shared IDs. Preserve archive access and resumable night sessions.
6. Expand in waves: A1 lesson 1, A1 lessons 2–4, remainder of A1, A2, then B1. Recheck the pilot gates for each wave. A1 emphasizes familiar everyday situations. A2 adds connected events, requests and changes of plan. B1 adds opinions, reasons, implied intent, register and longer passages. Increase linguistic complexity while keeping controls consistent. Keep all lessons accessible on the previous path until their replacement passes validation.
7. For blocked private assets, record the exact missing source, complete independent work and keep affected content disabled on the new path. Do not invent transcripts, media provenance or reviewer approval. Flag German/Persian semantic review and learner usability testing as pending when unavailable.

**Exit** — all levels have a coverage matrix, a disposition for each gap and tests for scope isolation. Report original strict failures even when a discrepancy is explained. No unresolved core objective may be labeled ready.

## Phase 7 — Engineering consolidation and rollout preparation

- Extract policy, evidence aggregation, question selection, next-action resolution and presentation into focused modules under the existing apps. Keep compatibility wrappers for public imports, session keys and URLs. Avoid broad renames during behavior changes. Separate authoring data from runtime policy. Keep one canonical event ledger and rebuildable summaries.
- Measure Today, map, lesson and session-start queries against small and large synthetic histories. Check the full history scans in progress and _review_inputs. Batch reads, avoid per-lesson queries and use indexed filters or rebuildable projections where measurements justify them. Verify equivalent outputs against the ledger. Document baseline and final query counts and timings on the same fixtures.
- Use additive migrations, resumable idempotent backfills, dry-run counts, reconciliation and a tested rollback path. Do not rewrite historical attempts or reapply FSRS events. Test two users, same unit number across levels, multiple devices, concurrent submissions and resuming old sessions. Include new state in applicable export and deletion paths.
- Roll out locally behind an independent per-lesson flag. Compare old/new results in shadow mode without double writes. Disable the flag to fall back to the legacy session renderer while keeping earned evidence and the corrected failure safeguards. Document how to pause rollout if sync errors, misleading completion or missing content appear.
- Update README, architecture decisions, implementation status and a release checklist. Keep code, migrations, tests and docs reviewable by phase. Do not deploy or run migrations on the owner's live database.

## Verification commands

Run from the repository root in PowerShell. First confirm effective settings point to a dedicated local test PostgreSQL instance and applicable services. The repository uses pytest-django and database reuse. Never reuse an unrelated test database. Use the actual dependency versions in the repository. Check command help when interfaces change.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 manage.py check --settings=config.settings.test
& $py -X utf8 manage.py makemigrations --check --dry-run --settings=config.settings.test
& $py -X utf8 -m pytest tests/test_a1_course.py tests/test_course_level_routes.py tests/test_placement.py -x --tb=short
& $py -X utf8 -m pytest tests/test_grading.py tests/test_normalization.py tests/test_session_sequencing.py
& $py -X utf8 -m pytest tests/test_a2_course.py tests/test_b1_course.py tests/test_tutor_night.py
node --check static/js/app.js
& $py -X utf8 manage.py content_coverage --self-study --strict
& $py -X utf8 manage.py content_coverage --packs content_packs/starten_a2 --csv data/startenA2Final.csv --level A2 --self-study --strict
& $py -X utf8 manage.py content_coverage --packs content_packs/starten_b1 --csv data/startenB1Final.csv --level B1 --self-study --strict
& $py -X utf8 -m pytest tests/ -ra --tb=short
git diff --check
```

Capture each exit code and output separately. Run new targeted tests as well. If CSS changes, use the existing npm run build:css and inspect the resulting diff. npm test was a placeholder at review time. Include browser tests separately. Run fresh-schema and upgrade tests on disposable databases. Record skips, timeouts, missing media and pre-existing failures. The old review did not complete the entire suite.

## Final acceptance and handoff

The implementation is ready for owner review when these journeys are evidenced:

- A learner answers every question incorrectly. Activity remains visible, no achievement is awarded, recovery is recommended and manual navigation still works.
- A strong learner avoids unnecessary repetitions, passes on unseen contexts and returns for a delayed probe. The report distinguishes first success from retention.
- A learner uses hints, transcripts and immediate corrections. The practice is useful but does not inflate independent evidence.
- A learner declines audio or microphone access, never types and can continue through every level using four choices. Unassessed listening or speaking is clearly indicated.
- A learner goes offline, resumes, submits a duplicate batch and switches accounts. No lost saved work, duplicate credit or cross-account leakage occurs.
- A returning learner with old sessions, placement, suspended words and exam access keeps historical records and can continue. Switching between A1/A2/B1 never leaks progress across courses.

At each phase update docs/LEARNING_REDESIGN_STATUS.md with the baseline commit, changed files, decisions, test commands and results, known limits, rollback steps and exact next task. At the end provide a concise Persian owner summary, screenshots, coverage reports, migration notes, regression evidence and outstanding human validation. Distinguish implemented, locally verified, learner-validated and deployed. Never claim improved real-world learning from passing software tests alone.

