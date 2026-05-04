"""
Reliability/Testing System for the music recommender.

Five categories validate the recommendation pipeline:
  1. Consistency           - same input -> same output
  2. Scoring validation    - genre bonus, energy Gaussian, mood bonus
  3. Ranking adjustments   - repeat decay, novelty boost, artist spread
  4. Edge cases            - ghost, contradiction, impossible target
  5. Explanation quality   - readable, pipe-separated, scoring details

Run:  pytest tests/test_reliability.py -v
"""

import os
import pytest

from src.recommender import (
    load_songs,
    score_song,
    recommend_songs,
    GENRE_MATCH_BONUS,
    MOOD_MATCH_BONUS,
)


SONGS_CSV = os.path.join("data", "songs.csv")


@pytest.fixture(scope="module")
def songs():
    return load_songs(SONGS_CSV)


# ---------------------------------------------------------------------------
# 1. Consistency tests
# ---------------------------------------------------------------------------

def test_deterministic_recommendations(songs):
    """Same profile -> identical recommendations across runs."""
    user_prefs = {
        "acousticness": 0.5,
        "genre": "pop",
        "mood": "happy",
        "energy": 0.8,
        "play_history": {1: 8, 5: 3},
    }
    rec1 = recommend_songs(user_prefs, songs, k=5)
    rec2 = recommend_songs(user_prefs, songs, k=5)

    ids1 = [(s["id"], score) for s, score, _ in rec1]
    ids2 = [(s["id"], score) for s, score, _ in rec2]
    assert ids1 == ids2


def test_score_song_is_deterministic(songs):
    """score_song() returns identical score and reasons across calls."""
    user_prefs = {"genre": "pop", "energy": 0.8}
    s1, r1 = score_song(user_prefs, songs[0])
    s2, r2 = score_song(user_prefs, songs[0])
    assert s1 == s2
    assert r1 == r2


# ---------------------------------------------------------------------------
# 2. Scoring validation tests
# ---------------------------------------------------------------------------

def test_genre_match_bonus_applied(songs):
    pop_song = next(s for s in songs if s["genre"] == "pop")
    score, reasons = score_song({"genre": "pop"}, pop_song)
    assert score >= GENRE_MATCH_BONUS
    assert any("genre match" in r.lower() for r in reasons)


def test_genre_mismatch_no_bonus(songs):
    non_pop = next(s for s in songs if s["genre"] != "pop")
    score, reasons = score_song({"genre": "pop"}, non_pop)
    assert not any("genre match" in r.lower() for r in reasons)
    assert score < GENRE_MATCH_BONUS


def test_mood_match_bonus_applied(songs):
    happy_song = next(s for s in songs if s["mood"] == "happy")
    score, _ = score_song({"mood": "happy"}, happy_song)
    assert score >= MOOD_MATCH_BONUS


def test_energy_proximity_gaussian(songs):
    """Songs near target energy score higher than songs far away."""
    user_prefs = {"energy": 0.8}
    high = [s for s in songs if s["energy"] >= 0.75]
    low = [s for s in songs if s["energy"] <= 0.35]
    assert high and low, "catalog needs both high and low energy songs"

    avg_high = sum(score_song(user_prefs, s)[0] for s in high) / len(high)
    avg_low = sum(score_song(user_prefs, s)[0] for s in low) / len(low)
    assert avg_high > avg_low


def test_acousticness_proximity_closer_scores_higher(songs):
    target = 0.9
    closest = min(songs, key=lambda s: abs(s["acousticness"] - target))
    farthest = max(songs, key=lambda s: abs(s["acousticness"] - target))
    s_close, _ = score_song({"acousticness": target}, closest)
    s_far, _ = score_song({"acousticness": target}, farthest)
    assert s_close > s_far


def test_no_preferences_yields_zero_score(songs):
    score, reasons = score_song({}, songs[0])
    assert score == 0.0
    assert any("no matching preferences" in r.lower() for r in reasons)


# ---------------------------------------------------------------------------
# 3. Ranking adjustment tests
# ---------------------------------------------------------------------------

def test_repeat_decay_suppresses_overplayed(songs):
    """A heavily-played song should not appear at rank #1."""
    target = songs[0]
    user_prefs = {
        "genre": target["genre"],
        "play_history": {target["id"]: 8},
    }
    recs = recommend_songs(user_prefs, songs, k=5)
    assert recs[0][0]["id"] != target["id"]


def test_novelty_boost_appears_in_explanation(songs):
    user_prefs = {"genre": "pop", "play_history": {}}
    recs = recommend_songs(user_prefs, songs, k=5)
    unheard_explanations = [expl for _, _, expl in recs]
    assert any("novelty boost" in expl.lower() for expl in unheard_explanations)


def test_artist_spread_prevents_duplicates(songs):
    """No artist appears twice in the top 5."""
    user_prefs = {"acousticness": 0.5, "genre": "pop", "play_history": {}}
    recs = recommend_songs(user_prefs, songs, k=5)
    artists = [s["artist"] for s, _, _ in recs]
    assert len(artists) == len(set(artists)), f"duplicate artists: {artists}"


def test_recommendations_sorted_descending(songs):
    user_prefs = {"genre": "pop", "energy": 0.8, "play_history": {}}
    recs = recommend_songs(user_prefs, songs, k=5)
    scores = [score for _, score, _ in recs]
    assert scores == sorted(scores, reverse=True)


# ---------------------------------------------------------------------------
# 4. Edge case tests
# ---------------------------------------------------------------------------

def test_ghost_profile_returns_k_songs(songs):
    """No preferences -> still returns k songs via novelty fallback."""
    recs = recommend_songs({"play_history": {}}, songs, k=5)
    assert len(recs) == 5
    for _, _, expl in recs:
        assert "novelty boost" in expl.lower()


def test_contradiction_profile_does_not_crash(songs):
    """High energy + sad mood + blues should still produce 5 recs."""
    user_prefs = {
        "genre": "blues",
        "mood": "sad",
        "energy": 0.9,
        "acousticness": 0.9,
        "play_history": {},
    }
    recs = recommend_songs(user_prefs, songs, k=5)
    assert len(recs) == 5


def test_impossible_target_midpoint(songs):
    """All features at 0.5 should produce valid recommendations."""
    user_prefs = {
        "energy": 0.5,
        "acousticness": 0.5,
        "valence": 0.5,
        "play_history": {},
    }
    recs = recommend_songs(user_prefs, songs, k=5)
    assert len(recs) == 5
    for _, score, _ in recs:
        assert score > 0


def test_k_larger_than_catalog_does_not_crash(songs):
    recs = recommend_songs({"play_history": {}}, songs, k=1000)
    assert len(recs) == len(songs)


def test_empty_catalog_returns_empty():
    recs = recommend_songs({"genre": "pop", "play_history": {}}, [], k=5)
    assert recs == []


# ---------------------------------------------------------------------------
# 5. Explanation quality tests
# ---------------------------------------------------------------------------

def test_explanations_are_non_empty_strings(songs):
    user_prefs = {"genre": "pop", "energy": 0.8, "play_history": {1: 3}}
    recs = recommend_songs(user_prefs, songs, k=5)
    for _, _, expl in recs:
        assert isinstance(expl, str) and expl.strip()


def test_explanations_use_pipe_separator(songs):
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8, "play_history": {}}
    recs = recommend_songs(user_prefs, songs, k=5)
    for _, _, expl in recs:
        reasons = [r.strip() for r in expl.split("|")]
        assert reasons and all(reasons)


def test_explanations_mention_scoring_components(songs):
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8, "play_history": {1: 3}}
    recs = recommend_songs(user_prefs, songs, k=5)
    keywords = ("match", "proximity", "boost", "decay", "penalty", "heard")
    for _, _, expl in recs:
        assert any(k in expl.lower() for k in keywords)
