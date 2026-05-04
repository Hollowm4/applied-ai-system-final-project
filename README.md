# 🎵 Music Recommender Simulation

## 1. Original Project & Goals

**Project Name**: Music Recommender Simulation (Modules 1-3)

This project builds a small-scale music recommendation system that represents songs and user taste profiles as data, designs a composite scoring rule that combines multiple signals (genre, mood, energy, acousticness, valence), and evaluates performance across diverse user profiles to understand how real-world recommenders balance personalization with fairness and diversity.

---

## 2. Title and Summary

**What It Does**: The system recommends personalized music by scoring each song against a user's preferences using Gaussian proximity matching (smooth bell curves rather than hard thresholds) combined with categorical bonuses. Rankings are adjusted by novelty boosts for unheard songs, decay multipliers for overplayed tracks, and artist spread penalties to ensure variety.

**Why It Matters**: Building a recommender from scratch exposes the hidden complexity in systems we use daily. This version is intentionally transparent—every recommendation includes human-readable reasoning about *why* it ranked where it did. This makes it possible to spot bias (does it unfairly favor high-energy songs?), understand failure modes (what happens when all features contradict each other?), and learn what design choices matter most.

---

## 3. Architecture Overview

The system has four layers:

1. **Data Input** — Load 18 songs from CSV and user preference profile
2. **Processing** — Score each song, apply ranking adjustments (decay, novelty, diversity)
3. **Output** — Display top 5 recommendations with color bars, numeric scores, and explanations
4. **Testing** — Validate consistency, scoring correctness, edge case handling, explanation quality

See **`design_and_architecture.md`** for a detailed system diagram and component breakdown.

---

## 4. Setup Instructions

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Create a virtual environment** (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\scripts\activate         # Windows
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```
   
   Required packages:
   - `pandas` — CSV parsing and data manipulation
   - `pytest` — Testing framework
   - `streamlit` — Interactive dashboards (optional)

3. **Run the recommender**:

   ```bash
   python -m src.main
   ```

   This loads 18 songs, applies your taste profile, and displays top 5 recommendations with scores and reasoning.

4. **Run tests**:

   ```bash
   # Run everything (recommender + reliability suite)
   python -m pytest tests/ -v

   # Run only the reliability suite
   python -m pytest tests/test_reliability.py -v

   # Run a single reliability test
   python -m pytest tests/test_reliability.py::test_deterministic_recommendations -v
   ```

   Expected output: **22 passed** (2 in `test_recommender.py` + 20 in `test_reliability.py`).

   ![Reliability test run — 22 passed](image-8.png)

### Test a Specific User Profile

Option A — edit `main.py` line ~42:

```python
ACTIVE_PROFILE = "contradiction"  # or "ghost", "overplayed", "impossible", "monopoly", "niche"
```

Then run: `python -m src.main`

Option B — set it as an environment variable. **The syntax depends on your shell**:

**PowerShell (Windows default in VS Code / Windows Terminal):**
```powershell
$env:ACTIVE_PROFILE = "contradiction"
python -m src.main

# Clear it afterward (optional):
Remove-Item Env:ACTIVE_PROFILE
```

**Bash / zsh / Git Bash (macOS, Linux, WSL):**
```bash
ACTIVE_PROFILE=contradiction python -m src.main
```

**CMD (Windows legacy):**
```cmd
set ACTIVE_PROFILE=contradiction && python -m src.main
```

> ⚠️ `VAR=value command` is **Bash-only** syntax. Running it in PowerShell gives `CommandNotFoundException` because PowerShell treats `ACTIVE_PROFILE=contradiction` as the command name. Use `$env:VAR = "value"` in PowerShell instead.

---

## 5. Sample Interactions

### Example 1: Baseline User (Pop Fan, Happy Mood)

**Input**:
```python
user_prefs = {
    "genre": "pop",
    "mood": "happy",
    "energy": 0.8,
    "acousticness": 0.5,
    "play_history": {1: 8, 5: 3}  # Sunrise City played 8 times, Gym Hero played 3 times
}
```

**Output** (top 3 of 5):
```
  1.  Rooftop Lights              Indigo Parade
        ████████████░░░░░░░░░░░░   2.93   indie pop · happy
      ▸ mood match (+1.5)
      ▸ energy proximity (+0.98)
      ★ novelty boost (unheard)

  2.  Gym Hero                    Max Pulse
        ███████░░░░░░░░░░░░░░░░░░   2.09   pop · intense
      ▸ genre match (+1.0)
      ▸ energy proximity (+0.84)
      ▾ heard ×0.74 (3 plays)

  3.  Sunrise City                Neon Echo
        ██████░░░░░░░░░░░░░░░░░░░░   2.04   pop · happy
      ▸ genre match (+1.0)
      ▸ mood match (+1.5)
      ▸ energy proximity (+1.00)
      ▾ repeat decay ×0.45 (8 plays)
```

**What's Happening**: 
- Rooftop Lights ranks #1 despite not being pop because it matches the mood (happy) and energy perfectly, and it's unheard (×1.18 novelty boost).
- Gym Hero ranks #2 despite perfect genre match because it's been heard 3 times (×0.74 decay).
- Sunrise City, the user's favorite pop song, drops to #3 because it's been heard 8 times (×0.45 decay is severe).

---

### Example 2: The Contradiction (High Energy + Sad)

**Input**:
```python
user_prefs = {
    "genre": "blues",
    "mood": "sad",
    "energy": 0.9,  # Contradiction: sad music is usually low energy
    "acousticness": 0.9,
    "play_history": {}
}
```

**Output** (top 2 of 5):
```
  1.  Crossroads at 3am           Delta Blue
        ██████████░░░░░░░░░░░░░░░   5.11   blues · sad
      ▸ genre match (+1.0)
      ▸ mood match (+1.5)
      ▸ energy proximity (+0.03)
      ▸ acousticness proximity (+0.80)
      ★ novelty boost (unheard)

  2.  Storm Runner                Voltline
        ░░░░░░░░░░░░░░░░░░░░░░░░░   1.18   rock · intense
      ▸ energy proximity (+1.00)
      ▸ acousticness proximity (+0.00)
      ★ novelty boost (unheard)
```

**What's Happening**: 
- Despite the contradiction, genre and mood bonuses are strong (+1.0 + +1.5 = +2.5) and outweigh the energy mismatch (blues at 0.1 energy vs. target 0.9 → very small Gaussian score).
- Storm Runner ranks #2 *only* because it matches high energy—a demonstration of how over-weighting one feature can produce sonically inconsistent recommendations.

---

### Example 3: Ghost Profile (No Preferences)

**Input**:
```python
user_prefs = {
    "play_history": {}  # No genre, mood, energy, acousticness, or valence set
}
```

**Output** (top 3 of 5):
```
  1.  Sunrise City                Neon Echo
        ░░░░░░░░░░░░░░░░░░░░░░░░░   0.00   pop · happy
      ▸ no matching preferences found
      ★ novelty boost (unheard)

  2.  Midnight Coding             LoRoom
        ░░░░░░░░░░░░░░░░░░░░░░░░░   0.00   lofi · chill
      ▸ no matching preferences found
      ★ novelty boost (unheard)

  3.  Storm Runner                Voltline
        ░░░░░░░░░░░░░░░░░░░░░░░░░   0.00   rock · intense
      ▸ no matching preferences found
      ★ novelty boost (unheard)
```

**What's Happening**: 
- All songs score 0.00 on content (no preferences to match). The only differentiator is novelty (×1.18 for all unheard songs).
- Ranking becomes essentially random among unheard songs—a graceful fallback but not ideal. This exposes a limitation: the system can't recommend without *some* signal.

---

## 6. Design Decisions

### **1. Gaussian Proximity Over Thresholds**

**Choice**: Songs score highest when their features *exactly* match the user's target, with smooth falloff as distance increases.

**Why**: A threshold like "energy between 0.7–0.9 = yes, else no" creates artificial cliffs. A song at 0.71 gets a bonus but 0.69 gets nothing. Gaussian curves are more intuitive—they reward "close enough" without requiring exact matches.

**Trade-off**: Requires more math but produces more nuanced, continuous recommendations.

---

### **2. Weighted Sum Over Sequential Filtering**

**Choice**: Combine all feature scores into one number, then sort.

**Why (Not)**: Sequential filtering (first sort by genre, then by energy within genre) treats features as a hierarchy. But what if a user cares equally about both? What if a perfect energy match matters more than a genre match?

**Our approach**: All features contribute to one score (×1.0 genre, ×2.0 energy, ×0.8 acousticness, etc.). This allows features to compete. A weak genre match can be outranked by a strong energy match if energy is weighted higher.

**Trade-off**: Requires careful weight tuning. After running experiments, we doubled `ENERGY_WEIGHT` to 2.0 and halved `GENRE_MATCH_BONUS` to 1.0 to shift the system from "find me music in my genre" to "find me music that *feels* right."

---

### **3. Continuous Repeat Decay Over Binary Removal**

**Choice**: Songs decay based on how many times they've been played, using formula: `multiplier = 1.18 / (1 + 0.20 × play_count)`

**Why**: 
- A song heard once shouldn't disappear (unlike hard filters).
- A song heard 50 times should rank much lower (decay to ~0.15×).
- The formula is smooth—no cliff at "5 plays" where the song suddenly vanishes.

**Trade-off**: Assumes play count = dislike, which isn't always true. A song played 8 times might be a favorite that got stuck in a shared playlist, not a song the user is tired of.

---

### **4. Artist Spread as Soft Penalty**

**Choice**: If the same artist appears twice in top 5, the second occurrence gets ×0.35 multiplier.

**Why (Not)**: A hard constraint like "one song per artist, period" would remove a genuinely better song by the same artist just for diversity. Our soft penalty respects the score while encouraging variety.

**Trade-off**: Could miss cases where a user specifically wants two songs by the same artist. The penalty is aggressive (×0.35) which may over-suppress them.

---

## 7. Testing Summary

### What Worked

✓ **Deterministic recommendations** — Running the same profile twice produces identical results. No randomness in the pipeline.

✓ **Gaussian proximity** — Songs closer to the user's target feature values consistently score higher. The bell curve behaves as designed.

✓ **Repeat decay suppresses overplayed songs** — A song played 8 times ranks much lower than an equivalent unheard song, even with genre match.

✓ **Artist spread prevents duplicates** — No artist appears twice in top 5 across all tested profiles.

✓ **Edge cases are handled gracefully** — Ghost profile (no prefs), contradiction profile (high energy + sad), impossible target (all features at 0.5) all return valid top-5 lists without crashing.

### What Didn't Work

✗ **Energy overweight** — After setting `ENERGY_WEIGHT = 2.0`, the contradiction profile shows Storm Runner (rock, intense) ranking #2 despite not being sad or acoustic. Energy proximity alone can override genre/mood.

✗ **Novelty multiplier is aggressive** — A weak song (score 0.1) boosted to 0.118 can rank above a heard song (0.11 × 0.45 = 0.0495). Freshness sometimes outweighs relevance.

✗ **Small catalog limits minority genres** — With only 1 classical song, users who match classical get Sunken Cathedral at rank 1, then default to acousticness neighbors that aren't thematically related.

✗ **Genre as all-or-nothing** — "indie pop" ≠ "pop" in exact string matching. A user who likes indie pop gets zero genre credit from pop songs, even though they're sonically adjacent.

### Key Learnings

1. **Weight tuning matters enormously.** The same scoring logic produces completely different rankings when you double energy importance and halve genre importance. Small coefficient changes → big behavioral changes.

2. **Edge cases reveal assumptions.** Testing the contradiction profile exposed that the system assumes all features are independent. Sadness usually comes with low energy, but the system doesn't know that.

3. **Transparency is a feature.** Being able to read "why" each song ranked where it did (genre match, energy proximity, repeat decay) made it trivial to debug surprising results.

4. **Real recommenders are much more complex.** This system ignores: tempo, danceability, artist familiarity, time-of-day listening patterns, skip signals, playlist context, and collaborative filtering. Spotify/YouTube use these and more.

### Reliability Test Suite (`tests/test_reliability.py`)

A 20-test suite covers five categories of behavior. All tests pass on the current build (22 total when combined with `test_recommender.py`):

![Reliability testing system diagram](assets/testing_system_diagram.svg)


| Category | Tests | What it verifies |
|----------|-------|------------------|
| **Consistency** | `test_deterministic_recommendations`, `test_score_song_is_deterministic` | Same input → identical scores, IDs, and reasons across runs |
| **Scoring validation** | `test_genre_match_bonus_applied`, `test_genre_mismatch_no_bonus`, `test_mood_match_bonus_applied`, `test_energy_proximity_gaussian`, `test_acousticness_proximity_closer_scores_higher`, `test_no_preferences_yields_zero_score` | Genre/mood bonuses fire only on matches, Gaussian proximity rewards closer values, empty profile yields a zero score |
| **Ranking adjustments** | `test_repeat_decay_suppresses_overplayed`, `test_novelty_boost_appears_in_explanation`, `test_artist_spread_prevents_duplicates`, `test_recommendations_sorted_descending` | Decay (×0.45 at 8 plays), novelty boost (×1.18), artist spread (×0.35), descending sort |
| **Edge cases** | `test_ghost_profile_returns_k_songs`, `test_contradiction_profile_does_not_crash`, `test_impossible_target_midpoint`, `test_k_larger_than_catalog_does_not_crash`, `test_empty_catalog_returns_empty` | Ghost / contradiction / midpoint / oversized k / empty catalog all return valid output |
| **Explanation quality** | `test_explanations_are_non_empty_strings`, `test_explanations_use_pipe_separator`, `test_explanations_mention_scoring_components` | Every recommendation has a non-empty, pipe-separated explanation that references a scoring component |

Run from the project root:

```bash
python -m pytest tests/test_reliability.py -v
```

See **`final.md`** for the complete Reliability & Testing System with code examples for all test cases.

---

## 8. Reflection

### What This Taught Me About AI & Recommenders

Building a recommender from scratch clarified why real systems are so intricate. The moment you have *multiple* signals (genre, mood, energy, acousticness, play history) you face *combinatorial* problems: How do you weight them? What if they contradict? How do you avoid one feature dominating all others? Multiplying these questions across millions of users, billions of songs, and real-time constraints explains why Spotify employs hundreds of engineers and still faces bias complaints.

The biggest surprise was how *narrow* the system's understanding of music is. It knows if a song is high-energy or acoustic or happy, but it doesn't know that a sad song *should* be low-energy, or that a user listening to classical music at 7am is probably in a different headspace than the same user listening to EDM at 11pm. Real recommenders use context (time, location, device type, recent listening history), and without it, you produce nonsense—like recommending fast metal to someone asking for relaxing music just because both have the same acousticness value.

Another insight: *fairness is built, not inherited.* This system has bias baked in. High-energy listeners are structurally favored (more songs near their target). Minority genres are structurally underserved (only 1 song each). Users who provide complete preference profiles get better results than casual users. None of this was intentional, but all of it emerged from the design. Fixing it requires explicit design choices (e.g., upweighting rare genres, context-aware weighting) rather than just "better" algorithms.

### How This Changed My Thinking About Real Recommenders

I now skeptically assume recommender outputs are *not* neutral. When Spotify tells me "Because you liked song X, we think you'll like song Y," it's saying more about Spotify's feature weights and training data than about what I'll actually like. The "Discover Weekly" playlist that feels magical is actually a complex combination of collaborative filtering (other users like me), content-based matching (acoustic properties), and diversity penalties (don't just give me one genre).

I also developed appreciation for *why* recommendations sometimes disappoint. It's not that the system is dumb—it's that the signals are limited. A song you skipped might have high content-based scores (matches your features perfectly) but you're skipping it anyway because you're in a different mood than when you set your preference, or you're sick of that artist, or you heard it yesterday. Real recommenders try to capture this with implicit signals (skips, saves, playlist placement), but a simple system like ours can't.

This project also made me respect the role of *human feedback* in building AI. I tested this system against my own intuitions about what should rank where, and I was surprised multiple times. That meant the system's behavior wasn't obvious-by-design, which is actually a *good* sign—it means the weights and thresholds were calibrated against real user expectations (or at least my expectations), not just arbitrary defaults.

### Key Takeaway

Recommenders are a microcosm of applied AI: they require balancing mathematical elegance (clean scoring formulas) with practical messiness (contradictory user preferences), they encode human bias invisibly (feature weights, training data), and they succeed only when transparently explained. This project taught me that the "intelligence" in AI recommendations isn't the algorithm—it's the decision to make it explainable, testable, and willing to fail gracefully when signals conflict.

---

## Documentation

For deeper dives, see:

- **`model_card.md`** — Model strengths, limitations, evaluation results, and future improvements
- **`design_and_architecture.md`** — System components, data flow, and design decisions in detail
- **`final.md`** — Reliability & testing system with test code and results

---

## Files

```
project/
├── README.md                       ← You are here
├── model_card.md                   ← Model documentation
├── design_and_architecture.md      ← System architecture & components
├── final.md                        ← Testing system & validation
├── requirements.txt                ← Dependencies
├── src/
│   ├── main.py                     ← CLI runner
│   └── recommender.py              ← Scoring & recommendation logic
├── tests/
│   ├── test_recommender.py         ← Unit tests (Song / UserProfile / Recommender)
│   └── test_reliability.py         ← Reliability suite (20 tests, 5 categories)
└── data/songs.csv                  ← 18 songs with attributes
```

---

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Run the recommender with default profile
python -m src.main

# Run with a test profile — shell-specific syntax:

#   PowerShell (Windows):
$env:ACTIVE_PROFILE = "contradiction"; python -m src.main

#   Bash / zsh / Git Bash (macOS, Linux, WSL):
ACTIVE_PROFILE=contradiction python -m src.main

#   CMD (Windows legacy):
set ACTIVE_PROFILE=contradiction && python -m src.main

# Run all tests (22 passed expected)
python -m pytest tests/ -v

# Run only the reliability suite (20 tests)
python -m pytest tests/test_reliability.py -v
```

---

**Last Updated**: May 2026  
**Status**: Complete ✓