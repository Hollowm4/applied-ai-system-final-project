# Music Recommender Simulation — Project Overarching Document

**Last Updated:** May 2026
**Status:** Complete ✓
**Repository root:** `applied-ai-system-final-project/`

This document is the single-source-of-truth overview of everything built and decided across the project — it ties together the recommender, the documentation set, the diagrams, and the reliability test suite into one narrative.

---

## 1. Project Summary

A small-scale, fully transparent music recommender that scores songs against a user's taste profile using:

- **Categorical bonuses** — genre and mood matches
- **Gaussian proximity** — smooth bell curves over energy, acousticness, and valence
- **Ranking adjustments** — repeat decay, novelty boost, and artist spread

Every recommendation includes human-readable reasoning, which makes it possible to:
- Spot bias (does the system unfairly favor high-energy songs?)
- Understand failure modes (what happens when features contradict?)
- Test correctness end-to-end without ML infrastructure.

Catalog: **18 songs** in [data/songs.csv](data/songs.csv) spanning 15 genres.

---

## 2. Repository Layout

```
applied-ai-system-final-project/
├── README.md                       ← Public-facing project overview
├── overarching.md                  ← THIS FILE — index of everything done
├── model_card.md                   ← Model strengths, limits, evaluation
├── design_and_architecture.md      ← System components & data flow
├── final.md                        ← Reliability & testing system writeup
├── music_recommender_system_diagram.svg   ← System architecture SVG (root)
├── requirements.txt                ← pandas, pytest, streamlit
├── assets/
│   └── testing_system_diagram.svg  ← Reliability/testing system SVG
├── data/
│   └── songs.csv                   ← 18-song catalog (10 attribute columns)
├── src/
│   ├── __init__.py
│   ├── main.py                     ← CLI runner + colorized output
│   └── recommender.py              ← Scoring, ranking, dataclasses
└── tests/
    ├── test_recommender.py         ← 2 unit tests (Song / UserProfile / Recommender)
    └── test_reliability.py         ← 20 reliability tests across 5 categories
```

Total: **22 tests passing** in ~1.2s.

---

## 3. What Was Built

### 3.1 The Recommender ([src/recommender.py](src/recommender.py))

| Component | Purpose |
|-----------|---------|
| `Song` dataclass | Typed song record (id, title, artist, genre, mood, energy, tempo_bpm, valence, danceability, acousticness) |
| `UserProfile` dataclass | Typed user profile (favorite_genre, favorite_mood, target_energy, likes_acoustic) |
| `Recommender` class | OOP interface with `recommend()` and `explain_recommendation()` |
| `load_songs(csv_path)` | Parses [data/songs.csv](data/songs.csv) into list of dicts |
| `score_song(user_prefs, song)` | Returns `(score, reasons)` per song using bonuses + Gaussian proximity |
| `recommend_songs(user_prefs, songs, k)` | Full pipeline: score → decay → spread → sort → top-k |

**Scoring constants (final tuning):**

```python
GENRE_MATCH_BONUS = 1.0      # halved from 2.0 — genre is a weaker signal
MOOD_MATCH_BONUS  = 1.5
ENERGY_WEIGHT     = 2.0      # doubled from 1.0 — energy is the primary signal
ACOUSTIC_WEIGHT   = 0.8
VALENCE_WEIGHT    = 0.8
ENERGY_SIGMA = ACOUSTIC_SIGMA = VALENCE_SIGMA = 0.22
```

**Ranking multipliers:**

| Mechanic | Formula | Effect |
|----------|---------|--------|
| Repeat decay | `1.18 / (1 + 0.20 × play_count)` | 0 plays → ×1.18; 8 plays → ×0.45 |
| Novelty boost | Built into the decay formula at `play_count = 0` | Unheard songs get ×1.18 |
| Artist spread | ×0.35 if artist already appears in top-5 window | Prevents duplicates |

### 3.2 The CLI ([src/main.py](src/main.py))

- Loads the catalog, applies the active taste profile, prints top-5 with colorized score bars.
- Bullet glyphs vary by reason type: `▸` match/proximity, `★` novelty, `▾` decay/penalty.
- Six built-in adversarial profiles via `ACTIVE_PROFILE`:
  - `contradiction` — high energy + sad mood
  - `ghost` — no preferences set
  - `overplayed` — favorite genre played 50×
  - `impossible` — all features at midpoint 0.5
  - `monopoly` — profile matches one artist twice
  - `niche` — only one catalog match exists

### 3.3 The Catalog ([data/songs.csv](data/songs.csv))

18 songs, 10 columns each: `id, title, artist, genre, mood, energy, tempo_bpm, valence, danceability, acousticness`.

Genre coverage: pop, indie pop, lofi, ambient, rock, metal, r&b, hip-hop, jazz, blues, synthwave, country, classical, reggae, funk (15 genres). Minority genres (classical, reggae, blues) have only 1 song each — a known limitation that surfaces in edge-case tests.

---

## 4. Documentation Set

| File | What it covers |
|------|----------------|
| [README.md](README.md) | Public-facing setup, sample interactions, design decisions, testing summary |
| [model_card.md](model_card.md) | Strengths, limitations, evaluation results, future improvements |
| [design_and_architecture.md](design_and_architecture.md) | Component-by-component breakdown, scoring formula, data flow example, extension guide |
| [final.md](final.md) | Reliability & testing system — full test code, expected outcomes, known issues |
| [overarching.md](overarching.md) | **(this file)** — index of all work, cross-references, decisions, and current status |

### Visual assets

| Diagram | Location | What it shows |
|---------|----------|---------------|
| System architecture | [music_recommender_system_diagram.svg](music_recommender_system_diagram.svg) | Data flow: CSV + user prefs → load → score → recommend → CLI |
| Reliability/testing system | [assets/testing_system_diagram.svg](assets/testing_system_diagram.svg) | Five test categories → pipeline layers tested → pytest result |
| `image-8.png` | project root | Screenshot of the 22-passed pytest run, embedded in [README.md](README.md) |

---

## 5. Reliability & Testing System

20 tests in [tests/test_reliability.py](tests/test_reliability.py), grouped into five categories:

| Category | # | Tests |
|----------|---|-------|
| **1. Consistency** | 2 | `test_deterministic_recommendations`, `test_score_song_is_deterministic` |
| **2. Scoring validation** | 6 | `test_genre_match_bonus_applied`, `test_genre_mismatch_no_bonus`, `test_mood_match_bonus_applied`, `test_energy_proximity_gaussian`, `test_acousticness_proximity_closer_scores_higher`, `test_no_preferences_yields_zero_score` |
| **3. Ranking adjustments** | 4 | `test_repeat_decay_suppresses_overplayed`, `test_novelty_boost_appears_in_explanation`, `test_artist_spread_prevents_duplicates`, `test_recommendations_sorted_descending` |
| **4. Edge cases** | 5 | `test_ghost_profile_returns_k_songs`, `test_contradiction_profile_does_not_crash`, `test_impossible_target_midpoint`, `test_k_larger_than_catalog_does_not_crash`, `test_empty_catalog_returns_empty` |
| **5. Explanation quality** | 3 | `test_explanations_are_non_empty_strings`, `test_explanations_use_pipe_separator`, `test_explanations_mention_scoring_components` |

Plus 2 unit tests in [tests/test_recommender.py](tests/test_recommender.py) for `Song` / `UserProfile` / `Recommender`.

**Run commands:**

```powershell
# All tests
python -m pytest tests/ -v

# Reliability suite only
python -m pytest tests/test_reliability.py -v

# Single test
python -m pytest tests/test_reliability.py::test_deterministic_recommendations -v
```

Expected: **22 passed** in ~1.2s.

---

## 6. Key Design Decisions (and why)

| Decision | Why |
|----------|-----|
| **Gaussian proximity over thresholds** | Smooth bell curves remove arbitrary cliffs (0.71 vs 0.69 shouldn't be all-or-nothing) |
| **Weighted sum over sequential filtering** | Lets features compete; a perfect energy match can outrank a genre match |
| **Continuous repeat decay over hard removal** | A song heard once shouldn't disappear; one heard 50× should tank gracefully |
| **Artist spread as soft penalty (×0.35)** | Respects underlying score — a much better song from same artist can still rank |
| **Final tuning: ENERGY_WEIGHT=2.0, GENRE_BONUS=1.0** | Shifted system from "match my genre" to "match how it feels" after experimentation |
| **Pure-Python, no ML libraries** | Keeps the system fully transparent and testable end-to-end |

---

## 7. Known Limitations (validated by tests)

1. **Energy overweight** — With `ENERGY_WEIGHT=2.0`, the contradiction profile shows Storm Runner (rock, intense) ranking #2 despite not being sad/acoustic. Energy proximity alone can override genre/mood.
2. **Novelty multiplier is aggressive** — Score 0.1 boosted to 0.118 can outrank 0.11 × 0.45 = 0.0495. Freshness sometimes outweighs relevance.
3. **Genre as exact string match** — "indie pop" ≠ "pop". No fuzzy matching or sub-genre awareness.
4. **Small catalog** — Minority genres (classical, reggae, blues) have only 1 song; niche-hunter profiles fall back to acousticness neighbors.
5. **No context awareness** — Same profile for work, exercise, sleep listening.
6. **No temporal trends** — Doesn't detect taste change over time.
7. **Tempo & danceability ignored** — Data exists in the CSV but unused.

---

## 8. Cross-Platform Run Notes

The "set env var for one command" syntax differs by shell — both [README.md](README.md) and this document call this out because it's the most common runtime stumble:

| Shell | Syntax |
|-------|--------|
| **PowerShell** (Windows default) | `$env:ACTIVE_PROFILE = "contradiction"; python -m src.main` |
| **Bash / zsh / Git Bash** | `ACTIVE_PROFILE=contradiction python -m src.main` |
| **CMD** (Windows legacy) | `set ACTIVE_PROFILE=contradiction && python -m src.main` |

The Bash form fails in PowerShell with `CommandNotFoundException` because PowerShell parses `ACTIVE_PROFILE=contradiction` as the command name.

---

## 9. Timeline of Work (from git history)

| Commit | What landed |
|--------|-------------|
| `4ae2f0d` | Initial commit |
| `4462397` | Add starter app |
| `f743f46` | Restructure: drop app/cli, add main runner |
| `c9b03ad` | Update README to reflect new run command |
| `62bed33` | Add `recommender` module with `Song` and `UserProfile` |
| `b8622aa` → `e86d1aa` | Implement core recommender functions |
| `3b4ef75` | Finalized everything (current head) |
| *(uncommitted)* | Reliability suite ([tests/test_reliability.py](tests/test_reliability.py)), testing-system SVG, README updates with cross-platform shell notes |

---

## 10. What Was Reflected On

Building this system clarified three things that translate directly to real-world AI:

1. **Weight tuning matters more than algorithm choice.** The same scoring logic produced very different rankings when energy weight doubled and genre bonus halved. Small coefficient changes → big behavioral shifts.
2. **Edge cases reveal hidden assumptions.** The contradiction profile exposed that the system treats every feature as independent. Sadness usually pairs with low energy, but the system has no way to know that.
3. **Transparency is a feature, not just documentation.** Reading "why" each song ranked where it did made it trivial to debug surprising results — and made the test suite straightforward to write, because each scoring component was already named and traceable.

Real recommenders (Spotify, YouTube) layer collaborative filtering, context awareness, implicit signals (skips, saves, dwell time), and continuous A/B testing on top of a base similar to this one. The "intelligence" isn't the algorithm — it's the decision to make outputs explainable, testable, and graceful under conflict.

---

## 11. How to Extend

| To add… | Touch these files |
|---------|-------------------|
| A new scoring feature (e.g. `tempo`) | [src/recommender.py](src/recommender.py) (`score_song`), [tests/test_reliability.py](tests/test_reliability.py) |
| A new adversarial profile | [src/main.py](src/main.py) `TEST_PROFILES` dict |
| A new test category | [tests/test_reliability.py](tests/test_reliability.py), then mirror it in [final.md](final.md) and [assets/testing_system_diagram.svg](assets/testing_system_diagram.svg) |
| Larger catalog | [data/songs.csv](data/songs.csv) — re-run all tests; minority-genre profiles are most sensitive |
| Web UI | New `app.py` calling `recommend_songs()`; consider Streamlit (already in requirements) or FastAPI |

---

## 12. Final Status

✅ Recommender implemented end-to-end with documented scoring formula
✅ CLI with color output and 6 adversarial profiles
✅ 22 tests passing across unit + reliability suites
✅ Two SVG diagrams (system architecture + testing system)
✅ Five complementary docs covering setup, design, architecture, testing, and this overarching index
✅ Cross-platform run instructions (PowerShell / Bash / CMD)

For day-to-day use, see [README.md](README.md). For deep dives:
- Architecture → [design_and_architecture.md](design_and_architecture.md)
- Tests → [final.md](final.md) + [tests/test_reliability.py](tests/test_reliability.py)
- Model behavior → [model_card.md](model_card.md)
