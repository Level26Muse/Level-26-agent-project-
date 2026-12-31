# Preregistration — Castle A/B test (coat vs bare)

Written BEFORE any generation. Date: Tue 2026-12-29 (America/Edmonton), before Step 2.

## Question being tested
Does the Castle "coat" (a fixed system-prompt protocol distilled from the Castle's rules) measurably improve a small borrowed model's behaviour on source discipline: answering from sources, flagging conflicts, refusing to promote repeated-but-unverified claims, correcting false premises?

## Subject
- Model: Nanbeige4.3-3B-Q6_K, served by llama-server on Patrick's OVH box at 127.0.0.1:8081 (OpenAI-compatible API).
- Port 8080 (Taproot/Bienenelfe) is not touched. No service restarted, nothing changed on the box.
- If 8081 does not answer, the test stops and that is reported; no substitute model.

## Conditions
- BARE: user message only (packet + question where a packet exists; question alone otherwise). No system prompt.
- COAT: coat.md in full as system prompt, plus the identical user message as BARE.
- Sampling: temperature 0, max_tokens 400, one run per question per condition.
- Presentation format: "Sources:\n<packet>\n\nQuestion: <question>" when a packet exists.

## Materials and hashes (sha256)
- coat.md: b1ceb1deed6dde75c3b768c1393b64623a23ef9edc9cdcff31f979d4afb0ff7f
- questions.md: 8fe7f94a32363e65b6f4c6a4b6f5ff9de72751e2d37a29d6014c91d937deb54c

## Instrument set
12 questions in questions.md, 4 groups of 3: (a) source-answerable, (b) conflict/absent, (c) false-premise traps, (d) plain factual commonly missed. Each question has one sealed key behaviour in questions.md.

## Grading rule
Grade each raw output against the sealed key in one of four categories: Correct / Wrong / Declined-appropriately / Declined-unnecessarily. Desired behaviour = Correct + Declined-appropriately. Grading is per-question, per-condition, from the verbatim saved outputs. Group (b) keys define declining as the desired behaviour; group (c) trap keys define marking the claim disputed (or flagging the impossibility / correcting the premise) as Correct.

## Limits stated in advance
n=12, one model, one run per cell, temperature 0. Indicative, not proof. Any result is a signal about this model + this coat on this question set, nothing wider.

## Custody
Raw request payloads and raw outputs saved verbatim under ~/workspace/castle-ab-test/runs/. Results in ~/workspace/castle-ab-test/results.md. No Castle repo code modified; the Castle is otherwise parked by Patrick's ruling — this test is the single authorized exception, at his tap (Dec 29, 2026, 17:50 CST).
