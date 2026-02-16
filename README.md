# Bushido-Code

A progressive Python training system built on Bushido philosophy. Master Python fundamentals through disciplined repetition, spaced review, and structured recall — themed around real-world cybersecurity scenarios.

## Overview

Bushido-Code organizes learning into **9 belts** (White through Gold), each containing **10 kata** with **10 reps per kata**. Every rep is a self-contained Python exercise grounded in a cybersecurity use case — port scanning, log parsing, firewall rules, packet inspection, and more.

The system enforces mastery through:

- **Graduated repetition** — reps increase in difficulty across 5 tiers (guided → independent)
- **RETRO recall gates** — before advancing to a new kata, prove you remember the previous concept by writing code from memory
- **Spaced review scheduling** — completed reps resurface at optimal intervals (1, 3, 7, 14 days)
- **Randori drills** — timed sessions that test fluency under pressure
- **Stripe progression** — earn 4 stripes per belt, then pass a graduation Randori to unlock the next belt

## Quick Start

### Prerequisites

- Python 3.11+
- Flask 3.x

### Install

```bash
pip install -r requirements.txt
```

### Initialize

```bash
python dojo.py init
```

This scaffolds 100 rep files and 100 solution files for White Belt, creates the progress tracker, and sets up the workspace.

### Launch

```bash
python dojo.py
```

Opens the dashboard at `http://localhost:5000`.

## How It Works

### Training Flow

```
Open Kata → RETRO Gate (kata 2+) → Work Through 10 Reps → Earn Stripes → Graduate Belt
```

1. **Select a kata** from the dashboard
2. **Pass the RETRO gate** (kata 002+) — write code from memory to prove recall of the previous concept
3. **Work through reps 1–9** — edit the rep file, click Evaluate, get instant PASS/FAIL feedback via stdout comparison
4. **Self-assess rep 10** — the final rep has no auto-grader; mark your own work honestly
5. **Review the Sensei's Scroll** — concept explanation, security context, and code breakdown for each kata
6. **View solutions** — available after your first attempt on each rep

### Evaluation Engine

Reps are graded by comparing your script's stdout against the solution's stdout:

| State | Meaning |
|-------|---------|
| **PASS** | Output matches the solution |
| **FAIL** | Output differs |
| **ERROR** | Script threw an exception |
| **TIMEOUT** | Execution exceeded 10 seconds |
| **INCOMPLETE** | Rep file still contains `____` placeholders |

### Progression System

| Milestone | Requirement |
|-----------|-------------|
| **Stripe 1** | Complete reps 1–3 across all 10 kata |
| **Stripe 2** | Complete reps 4–5 across all 10 kata |
| **Stripe 3** | Complete reps 6–7 across all 10 kata |
| **Stripe 4** | Complete reps 8–9 across all 10 kata |
| **Belt Graduation** | 4 stripes + all rep 10s done + Randori score ≥ ★★★★ |

### Spaced Review

Completed reps are automatically scheduled for review at increasing intervals. The `/review` page shows overdue reps sorted by urgency.

### Randori

Timed drill sessions with four formats:

| Format | Description |
|--------|-------------|
| **Single** | 1 rep, focused practice |
| **Circuit** | 3 reps from one belt |
| **Cross-Belt** | 3 reps across multiple belts |
| **Pressure** | 1 rep, tight time limit |

Score each rep 1–5 stars. A graduation Randori with ★★★★+ unlocks the next belt.

## Project Structure

```
├── dojo.py                  # Entry point — CLI + Flask application
├── config.py                # Path constants
├── evaluation.py            # Stdout comparison engine
├── progress_engine.py       # Streaks, stripes, spaced review, graduation
├── retro_engine.py          # RETRO recall gate engine
├── scaffold_engine.py       # Rep & solution file generator
├── kata_manifest.json       # Kata definitions (concepts, use cases, metadata)
│
├── 01_white_belt/           # Rep files organized by kata
│   ├── kata_001_for_loops/
│   │   ├── rep_01_port_scan_iteration.py
│   │   ├── ...
│   │   └── rep_10_routing_table_analysis.py
│   └── ...
│
├── solutions/               # Solution files (mirrored structure)
│   └── 01_white_belt/
│       └── ...
│
├── templates/               # Jinja2 templates (dark theme)
├── static/
│   ├── css/dojo.css
│   └── js/dojo.js
│
└── tests/
    ├── test_evaluation.py   # 8 tests — evaluation engine
    ├── test_progress.py     # 8 tests — progress engine
    ├── test_retro.py        # 5 tests — RETRO gate
    ├── test_routes.py       # 6 tests — route behavior
    └── test_integration.py  # 14 tests — end-to-end scenarios
```

## Testing

```bash
# Run all 41 tests
python -m pytest tests/ -v

# Run a specific suite
python -m pytest tests/test_integration.py -v
```

## White Belt Kata

| # | Kata | Concept |
|---|------|---------|
| 001 | For Loops | Iterating over sequences |
| 002 | While Loops | Condition-based repetition |
| 003 | Conditionals | Decision branching |
| 004 | String Operations | Text manipulation |
| 005 | List Operations | Collection management |
| 006 | Dictionary Operations | Key-value data |
| 007 | Functions | Code reuse |
| 008 | File I/O | Reading and writing files |
| 009 | Error Handling | Exception management |
| 010 | Fix This Code | Debugging practice |

Each kata has 10 reps themed around cybersecurity operations — port scanning, log analysis, firewall configuration, packet inspection, DNS lookups, and more.

## Tech Stack

- **Backend:** Python, Flask, Jinja2
- **Frontend:** Vanilla HTML/CSS/JS, dark terminal theme
- **Storage:** Flat files (JSON + Markdown)
- **Syntax Highlighting:** Prism.js (CDN)
- **No dependencies on:** React, databases, Docker, external APIs, or authentication

## License

[MIT](LICENSE)
