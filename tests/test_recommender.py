from src.recommender import (Song, UserProfile, Recommender,
                             score_song, compute_confidence, confidence_level)


def make_small_recommender() -> Recommender:
    songs = [
        Song(
            id=1,
            title="Test Pop Track",
            artist="Test Artist",
            genre="pop",
            mood="happy",
            energy=0.8,
            tempo_bpm=120,
            valence=0.9,
            danceability=0.8,
            acousticness=0.2,
        ),
        Song(
            id=2,
            title="Chill Lofi Loop",
            artist="Test Artist",
            genre="lofi",
            mood="chill",
            energy=0.4,
            tempo_bpm=80,
            valence=0.6,
            danceability=0.5,
            acousticness=0.9,
        ),
    ]
    return Recommender(songs)


def test_recommend_returns_songs_sorted_by_score():
    user = UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.8,
        likes_acoustic=False,
    )
    rec = make_small_recommender()
    results = rec.recommend(user, k=2)

    assert len(results) == 2
    # The pop, happy, high energy song should score higher
    assert results[0].genre == "pop"
    assert results[0].mood == "happy"


def test_explain_recommendation_returns_non_empty_string():
    user = UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.8,
        likes_acoustic=False,
    )
    rec = make_small_recommender()
    song = rec.songs[0]

    explanation = rec.explain_recommendation(user, song)
    assert isinstance(explanation, str)
    assert explanation.strip() != ""


def test_confidence_score_in_valid_range():
    """Confidence values must always be between 0.0 and 1.0."""
    assert compute_confidence(0.0) == 0.0
    assert compute_confidence(10.0) == 1.0
    assert compute_confidence(5.0) == 0.5
    # Clamp edge cases
    assert compute_confidence(-1.0) == 0.0
    assert compute_confidence(15.0) == 1.0


def test_confidence_level_classification():
    """Confidence levels must follow HIGH/MEDIUM/LOW thresholds."""
    assert confidence_level(0.9) == "HIGH"
    assert confidence_level(0.7) == "HIGH"
    assert confidence_level(0.6) == "MEDIUM"
    assert confidence_level(0.5) == "MEDIUM"
    assert confidence_level(0.4) == "LOW"
    assert confidence_level(0.0) == "LOW"


def test_score_song_no_negative_scores():
    """Scores should never be negative, even with extreme mismatches."""
    prefs = {
        "genre": "reggaeton",
        "mood": "dreamy",
        "energy": 0.0,
        "valence": 0.0,
        "acousticness": 0.0,
        "tempo_bpm": 40,
    }
    song = {
        "id": 99, "title": "Extreme Mismatch", "artist": "Test",
        "genre": "metal", "mood": "angry",
        "energy": 1.0, "valence": 1.0, "danceability": 1.0,
        "acousticness": 1.0, "tempo_bpm": 200,
    }
    score, reasons = score_song(prefs, song)
    assert score >= 0.0
    assert len(reasons) > 0


def test_score_song_perfect_match():
    """A perfect match should score close to the maximum."""
    prefs = {
        "genre": "pop", "mood": "happy",
        "energy": 0.80, "valence": 0.80,
        "acousticness": 0.20, "tempo_bpm": 120,
    }
    song = {
        "id": 1, "title": "Perfect", "artist": "Test",
        "genre": "pop", "mood": "happy",
        "energy": 0.80, "valence": 0.80, "danceability": 0.80,
        "acousticness": 0.20, "tempo_bpm": 120,
    }
    score, _ = score_song(prefs, song)
    assert score == 10.0
