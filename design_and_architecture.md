# Design and Architecture

## System Overview

The Music Recommender Simulation is a small, transparent recommendation pipeline. It uses a CSV catalog and a user preference dictionary to produce ranked song recommendations with human-readable explanations.

```text
data/songs.csv
      |
      v
load_songs()
      |
      v
score_song() for each catalog item
      |
      v
repeat decay + novelty boost + artist spread
      |
      v
recommend_songs()
      |
      v
src/main.py CLI output
```

## Main Components

| Component | File | Responsibility |
|---|---|---|
| Catalog loader | `src/recommender.py` | Reads `data/songs.csv` and converts values to typed Python fields |
| Scorer | `src/recommender.py` | Computes genre, mood, energy, acousticness, and valence scores |
| Ranking pipeline | `src/recommender.py` | Applies play-history decay, novelty boost, artist spread, sorting, and top-k slicing |
| OOP wrapper | `src/recommender.py` | Exposes `Song`, `UserProfile`, and `Recommender` for unit tests and future integrations |
| CLI runner | `src/main.py` | Selects a profile, runs recommendations, and prints formatted explanations |
| Reliability tests | `tests/test_reliability.py` | Verifies deterministic, explainable behavior across normal and edge-case inputs |

## Scoring Formula

For each song, the base score starts at `0.0`.

Categorical matches add flat bonuses:

```text
genre match: +1.0
mood match:  +1.5
```

Numeric features use Gaussian proximity:

```text
exp(-((song_value - target_value)^2) / (2 * sigma^2))
```

The weighted numeric contributions are:

```text
energy:       gaussian * 2.0
acousticness: gaussian * 0.8
valence:      gaussian * 0.8
```

This avoids hard thresholds. A song near the target still receives partial credit, while a distant song smoothly approaches zero.

## Ranking Adjustments

After base scoring, each song is adjusted by play history:

```text
decay = 1.18 / (1 + 0.20 * play_count)
```

With the default formula:

- 0 plays receives a novelty boost of `1.18x`.
- 3 plays receives a mild decay of about `0.74x`.
- 8 plays receives a stronger decay of about `0.45x`.

The pipeline then applies an artist spread penalty. If the same artist appears again after already being seen in the top-five ranking window, the later song is multiplied by `0.35`.

## Design Decisions

| Decision | Reason |
|---|---|
| Gaussian proximity instead of thresholds | Prevents artificial cliffs around numeric preferences |
| Weighted sum instead of sequential filtering | Allows strong matches in one feature to compete with weaker matches elsewhere |
| Repeat decay instead of hard removal | Keeps familiar songs available while reducing overexposure |
| Artist spread as a soft penalty | Encourages variety without banning duplicate artists completely |
| Plain Python instead of ML libraries | Keeps the system readable, deterministic, and easy to test |

## Extension Points

To add a new song feature such as tempo:

1. Confirm the column exists in `data/songs.csv`.
2. Add a target preference key to the user profile dictionary.
3. Add a weighted contribution inside `score_song()`.
4. Add reliability tests showing closer tempo values score higher.
5. Update `README.md`, `model_card.md`, and this file.

To add a web UI, call `load_songs()` and `recommend_songs()` from a new app entry point. The recommender logic is already isolated from the CLI.
