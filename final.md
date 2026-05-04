# Reliability and Testing System

## Summary

The project includes a reliability suite that checks whether the recommender is deterministic, explainable, and resilient to edge cases.

Run all tests from the project root:

```powershell
py -m pytest tests/ -v
```

Expected result:

```text
22 passed
```

## Test Coverage

| Category | Tests | Purpose |
|---|---:|---|
| Consistency | 2 | Same inputs produce the same scores, reasons, and rankings |
| Scoring validation | 6 | Genre, mood, energy, acousticness, and empty-profile behavior are correct |
| Ranking adjustments | 4 | Repeat decay, novelty boost, artist spread, and sorting behave as intended |
| Edge cases | 5 | Ghost, contradiction, midpoint, oversized `k`, and empty catalog cases do not crash |
| Explanation quality | 3 | Recommendation explanations are non-empty, readable, and component-based |
| Unit interface | 2 | `Song`, `UserProfile`, and `Recommender` expose the expected API |

## Important Behaviors Verified

The suite verifies that:

- `recommend_songs()` is deterministic.
- `score_song()` is deterministic.
- Exact genre and mood matches add their bonuses.
- Gaussian proximity rewards songs closer to the target value.
- A profile with no preferences receives a zero base score and a clear explanation.
- Overplayed songs are suppressed by repeat decay.
- Unheard songs mention novelty in their explanations.
- Duplicate artists are discouraged in the top five.
- Recommendations are sorted from highest score to lowest score.
- Empty catalogs and large `k` values are handled safely.

## Edge Profiles

The reliability tests include profiles designed to expose weak spots:

- **Ghost profile:** no preferences, only fallback ranking.
- **Contradiction profile:** high energy plus sad acoustic blues.
- **Impossible target:** numeric features set to the midpoint.
- **Overplayed profile:** matching songs with high play counts.
- **Niche profile:** a sparse genre with only one direct catalog match.

These profiles are useful because they check more than happy-path correctness. They reveal assumptions about feature independence, catalog imbalance, and how much novelty should matter.

## Latest Verification

On May 4, 2026, the full test suite was run locally with:

```powershell
py -m pytest tests/ -v
```

Result:

```text
22 passed in 0.61s
```

The sandboxed `python` command was not available in this shell, so verification used the Windows `py` launcher.
