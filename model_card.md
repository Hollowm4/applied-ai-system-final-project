# Model Card: Music Recommender Simulation

## 1. Model Name

**Sonic Compass** is a transparent, rule-based music recommender for classroom exploration.

---

## 2. Intended Use

This system recommends songs from a small CSV catalog by returning a ranked list of `(song, score, explanation)` results. It is intended for learning how recommendation systems combine signals, expose trade-offs, and fail gracefully under edge cases.

The project is not intended for production use or real listener personalization. It has no account system, no streaming behavior, no collaborative filtering, and no live feedback loop.

The model assumes:

- Preferences are static while a recommendation run is happening.
- Play count is a rough proxy for overexposure.
- Genre, mood, energy, acousticness, and valence can be scored independently.
- One user profile represents the listening context, even though real people often have different modes for work, exercise, sleep, or commuting.

---

## 3. How the Model Works

Each song includes categorical tags (`genre`, `mood`) and numeric audio features (`energy`, `tempo_bpm`, `valence`, `danceability`, `acousticness`). The current scorer uses genre, mood, energy, acousticness, and valence. Tempo and danceability are stored in the dataset but are not yet part of the score.

The scoring process is:

1. Add a flat bonus for an exact genre match.
2. Add a flat bonus for an exact mood match.
3. Use Gaussian proximity for energy, acousticness, and valence so near matches receive partial credit instead of being rejected by a hard cutoff.
4. Apply repeat decay to songs the user has heard before.
5. Apply a novelty boost to unheard songs.
6. Apply an artist spread penalty when the same artist would otherwise dominate the top results.

The final tuning is:

```python
GENRE_MATCH_BONUS = 1.0
MOOD_MATCH_BONUS = 1.5
ENERGY_WEIGHT = 2.0
ACOUSTIC_WEIGHT = 0.8
VALENCE_WEIGHT = 0.8
```

This means the recommender prioritizes how a song feels energetically more than exact genre matching.

---

## 4. Data

The catalog contains 18 songs in `data/songs.csv`. Each row has 10 fields: `id`, `title`, `artist`, `genre`, `mood`, `energy`, `tempo_bpm`, `valence`, `danceability`, and `acousticness`.

The catalog spans 15 genres: pop, indie pop, lofi, ambient, rock, metal, r&b, hip-hop, jazz, blues, synthwave, country, classical, reggae, and funk.

It includes 14 mood tags: happy, chill, intense, relaxed, focused, moody, romantic, nostalgic, confident, serene, euphoric, melancholic, dark, and sad.

The data is intentionally small, which makes the system easy to inspect but also creates bias. Pop and lofi have more representation than classical, reggae, blues, country, funk, metal, r&b, or hip-hop, so some user profiles have more good matches than others.

---

## 5. Strengths

The system works best when the user gives clear numeric preferences, especially for energy and acousticness. In those cases, Gaussian scoring produces intuitive rankings because close matches rise naturally without requiring exact values.

Its strongest feature is explainability. Every result lists the components that affected its score, such as `genre match`, `energy proximity`, `novelty boost`, or `repeat decay`. That makes surprising recommendations easy to debug.

The artist spread penalty also improves variety by preventing one artist from taking multiple slots in the top five when there are reasonable alternatives.

---

## 6. Limitations and Bias

The recommender struggles most with sparse or contradictory profiles. A profile that asks for sad, acoustic, high-energy blues exposes a weakness: the system scores each feature independently, so a high-energy rock song can rank well even if it is emotionally mismatched.

Known limitations:

- Exact genre matching treats related styles as unrelated. For example, `indie pop` does not receive partial credit for `pop`.
- Tempo and danceability are available but ignored.
- Minority genres have only one catalog entry each.
- High-energy users have more nearby catalog options than low-energy users.
- Users who provide more preferences can accumulate higher scores than users who provide only one signal.
- Novelty can sometimes outweigh relevance because every unheard song receives a multiplier.

These are useful classroom findings because they show how bias can appear even in a simple, transparent system.

---

## 7. Evaluation

The project includes 22 automated tests:

- 2 unit tests for the `Song`, `UserProfile`, and `Recommender` interface.
- 20 reliability tests covering determinism, scoring validation, ranking adjustments, edge cases, and explanation quality.

Important profiles tested include:

- **Baseline:** pop preference with some play history.
- **Ghost:** no preferences beyond play history.
- **Contradiction:** high energy plus sad blues.
- **Impossible target:** midpoint values for all numeric features.
- **Niche:** classical, melancholic, low-energy, highly acoustic.
- **Overplayed:** strong preference for songs that have already been heard many times.

Latest local verification:

```text
22 passed in 0.61s
```

---

## 8. Future Work

The highest-value improvements would be:

- Add tempo and danceability scoring.
- Add fuzzy or hierarchical genre matching.
- Add genre diversity alongside artist diversity.
- Infer target energy and acousticness from play history.
- Support multiple listening contexts, such as focus, workout, commute, and sleep.
- Make novelty conditional on content relevance so weak matches are not over-promoted.

---

## 9. Reflection

This project shows that recommender quality depends as much on feature design and weight tuning as on the algorithm itself. Even a small rule-based system can produce biased or surprising results when the catalog is uneven, user preferences conflict, or one scoring feature dominates the rest.

The biggest lesson is that transparency matters. Because the recommender explains every score, its mistakes are visible, testable, and improvable.
