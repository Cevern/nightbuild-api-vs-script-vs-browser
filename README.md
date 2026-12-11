# API vs Python Script vs AI Clicking the Browser: the test log

Test data for the Nightbuild video "API vs Script vs AI Clicking the Browser: I Tested All Three" (December 2026).

## The question

How many times was the English Wikipedia article about Claude (the AI model by Anthropic) viewed from 11 November to 10 December 2026, both days included? Human views only (agent `user`), all platforms. Report the total, the daily average and the busiest day.

**Ground truth** (Wikimedia Pageviews API, article "Claude (AI)"): 207,108 views, 6,904 per day, busiest day 19 November 2026 with 15,114.

**The trap:** "Claude (language model)" is an old redirect to "Claude (AI)". Views of a redirect are counted separately, so that title gives 11,995 views, about 17 times too low.

## Setup

- Same AI model for every run (Claude Sonnet 5.5, as a sub-agent), same instructions. Only the method line changed.
- **A, API:** official Wikimedia APIs with curl, no browser.
- **B, Python script:** write a Playwright script that reads the rendered Pageviews Analysis page (pageviews.wmcloud.org). No API calls, no network interception.
- **C, AI in the browser:** Claude in Chrome only, reading pages like a person. No scripts, no API.
- Three runs per method, one run at a time.
- Note: the B and C instructions named the Pageviews tool as the start page, where a guessed title works without any error. The A instructions had no start page.

## Results

| Run | Answer (total views) | Correct? | Time | Model calls | Failed tool calls | Net work tokens |
|---|---|---|---|---|---|---|
| A1 API | 207,108 | Yes | 8.4 s | 3 | 0 | 25,070 |
| A2 API | 207,108 | Yes | 8.3 s | 3 | 0 | 25,056 |
| A3 API | 207,108 | Yes | 8.2 s | 3 | 0 | 25,058 |
| B1 script | 11,995 | No (redirect) | 186.7 s | 8 | 2 | 139,027 |
| B2 script | 11,995 | No (redirect) | 180.8 s | 9 | 5 | 150,789 |
| B3 script | 207,108 | Yes | 223.5 s | 8 | 3 | 122,139 |
| C1 Chrome | 11,995 | No (redirect) | 14.7 s | 7 | 1 | 114,993 |
| C2 Chrome | 207,108 | Yes | 21.3 s | 10 | 0 | 188,225 |
| C3 Chrome | 11,995 | No (redirect) | 15.2 s | 8 | 0 | 140,982 |

**Scripts run again without the AI** (three times each, 0 AI tokens): run 1 6.5–7.8 s, run 2 7.7–8.1 s, run 3 8.0–10.7 s. Each script returns the same answer every time, including the wrong ones.

## What it shows

1. The API won this test on speed, cost and accuracy: 3 out of 3, with 5–7 times fewer tokens than the other two methods.
2. The API does not protect you from the trap by itself. Checking where a title points was one cheap extra call, and all three API runs made it.
3. The browser was faster than writing a script the first time, but it costs the same again on every run.
4. The script is the only method that becomes free to repeat, and it repeats its mistakes exactly.
5. The browser reads the screen, not the data: the chart is a canvas, so one run found the busiest day by counting bars.

## How it was measured

- **Time:** the sub-agent's duration, checked against the timestamps in its log.
- **Net work tokens:** context added beyond the first model call, summed over all model calls, plus the tokens the model wrote. The fixed system prompt and tool list (about 80,000 tokens per call) are left out. Methods with many model calls get a small extra from the tool framework itself.
- **Failed tool calls:** tool results marked as errors in the log.

## Limits

One task, read-only (no forms, uploads or logins), three runs per method, one model. Treat it as a well-documented example, not a benchmark.

## Files

- `measurements.json`: every run, with the ground truth.
- `scripts/`: the three Playwright scripts the AI wrote (runs B1–B3). Run with `python script-run1.py` after `pip install playwright` and `playwright install chromium`.
