import csv
import os
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

TEMPO_RANGE = 108  # max BPM (168) - min BPM (60) in our catalog
MAX_SCORE = 10.0   # theoretical ceiling: genre(3) + mood(2) + energy(2.5) + valence(1) + acousticness(1) + tempo(0.5)

# --- Confidence level thresholds ---
CONFIDENCE_HIGH = 0.7
CONFIDENCE_MEDIUM = 0.5


def confidence_level(confidence: float) -> str:
    """Classify a 0-1 confidence value into HIGH, MEDIUM, or LOW."""
    if confidence >= CONFIDENCE_HIGH:
        return "HIGH"
    elif confidence >= CONFIDENCE_MEDIUM:
        return "MEDIUM"
    return "LOW"


def compute_confidence(score: float, max_score: float = MAX_SCORE) -> float:
    """Normalize a raw score into a 0-1 confidence value."""
    return round(min(max(score / max_score, 0.0), 1.0), 2)


@dataclass
class Song:
    """Represents a song and its attributes."""
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float


@dataclass
class UserProfile:
    """Represents a user's taste preferences."""
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool
    target_valence: float = 0.60
    target_acousticness: float = 0.50
    target_tempo_bpm: float = 100.0


class Recommender:
    """OOP implementation of the recommendation logic."""

    def __init__(self, songs: List[Song]):
        self.songs = songs

    @staticmethod
    def _song_to_dict(song: Song) -> Dict:
        """Convert a Song dataclass to the dict format used by score_song()."""
        return asdict(song)

    @staticmethod
    def _profile_to_dict(user: UserProfile) -> Dict:
        """Convert a UserProfile dataclass to the dict format used by score_song()."""
        return {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            "valence": user.target_valence,
            "acousticness": user.target_acousticness,
            "tempo_bpm": user.target_tempo_bpm,
        }

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """
        Scores all songs against the user profile and returns the top-k
        songs sorted by score descending.
        """
        prefs = self._profile_to_dict(user)
        scored = []
        for song in self.songs:
            song_dict = self._song_to_dict(song)
            total, _ = score_song(prefs, song_dict)
            scored.append((song, total))

        scored.sort(key=lambda x: x[1], reverse=True)
        logger.info("Generated %d recommendations for genre=%s, mood=%s",
                     k, user.favorite_genre, user.favorite_mood)
        return [song for song, _ in scored[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """
        Generates a human-readable explanation of why a song was
        recommended for a given user profile.
        """
        prefs = self._profile_to_dict(user)
        song_dict = self._song_to_dict(song)
        total, reasons = score_song(prefs, song_dict)
        conf = compute_confidence(total)
        level = confidence_level(conf)

        lines = [f"Score: {total:.2f}/{MAX_SCORE:.2f} (confidence: {conf} [{level}])"]
        lines.extend(f"  - {r}" for r in reasons)
        explanation = "\n".join(lines)
        logger.debug("Explanation for '%s': %s", song.title, explanation)
        return explanation


def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file and returns a list of dictionaries.

    Each row becomes a dict keyed by column header. Numeric fields
    (id, energy, tempo_bpm, valence, danceability, acousticness) are
    cast to int or float so they can be used in scoring math.
    """
    numeric_fields = {"id": int, "energy": float, "tempo_bpm": float,
                      "valence": float, "danceability": float, "acousticness": float}

    if not os.path.isabs(csv_path) and not os.path.exists(csv_path):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base, csv_path)

    songs = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for field, cast in numeric_fields.items():
                row[field] = cast(row[field])
            songs.append(row)

    logger.info("Loaded %d songs from %s", len(songs), csv_path)
    return songs


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against user preferences.

    Returns:
        (score, reasons) where score is 0.0-10.0 and reasons is a list
        of human-readable strings explaining each scoring component.
    """
    score = 0.0
    reasons = []

    # --- Categorical features (binary match) ---

    # Genre match: +3.0
    if user_prefs["genre"] == song["genre"]:
        score += 3.0
        reasons.append(f"genre matched ({song['genre']}): +3.00")
    else:
        reasons.append(f"genre mismatch ({song['genre']} != {user_prefs['genre']}): +0.00")

    # Mood match: +2.0
    if user_prefs["mood"] == song["mood"]:
        score += 2.0
        reasons.append(f"mood matched ({song['mood']}): +2.00")
    else:
        reasons.append(f"mood mismatch ({song['mood']} != {user_prefs['mood']}): +0.00")

    # --- Numerical features (closeness scoring) ---

    # Energy: (1 - |diff|) x 2.5
    energy_closeness = 1 - abs(user_prefs["energy"] - song["energy"])
    energy_pts = energy_closeness * 2.5
    score += energy_pts
    reasons.append(f"energy closeness ({song['energy']:.2f} vs {user_prefs['energy']:.2f}): +{energy_pts:.2f}")

    # Valence: (1 - |diff|) x 1.0
    valence_closeness = 1 - abs(user_prefs["valence"] - song["valence"])
    valence_pts = valence_closeness * 1.0
    score += valence_pts
    reasons.append(f"valence closeness ({song['valence']:.2f} vs {user_prefs['valence']:.2f}): +{valence_pts:.2f}")

    # Acousticness: (1 - |diff|) x 1.0
    acousticness_closeness = 1 - abs(user_prefs["acousticness"] - song["acousticness"])
    acousticness_pts = acousticness_closeness * 1.0
    score += acousticness_pts
    reasons.append(f"acousticness closeness ({song['acousticness']:.2f} vs {user_prefs['acousticness']:.2f}): +{acousticness_pts:.2f}")

    # Tempo: (1 - |diff| / TEMPO_RANGE) x 0.5
    tempo_closeness = 1 - abs(user_prefs["tempo_bpm"] - song["tempo_bpm"]) / TEMPO_RANGE
    tempo_pts = max(tempo_closeness, 0) * 0.5
    score += tempo_pts
    reasons.append(f"tempo closeness ({song['tempo_bpm']:.0f} vs {user_prefs['tempo_bpm']:.0f} bpm): +{tempo_pts:.2f}")

    final_score = round(score, 2)
    logger.debug("Scored '%s' at %.2f for genre=%s", song.get("title", "?"), final_score, user_prefs["genre"])
    return final_score, reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, float, str]]:
    """
    Scores every song, sorts by score descending, returns top-k as
    (song_dict, score, confidence, explanation) tuples.

    The confidence value (0.0-1.0) is integrated into the result so
    downstream display logic can flag weak matches.
    """
    scored = []
    for song in songs:
        total, reasons = score_song(user_prefs, song)
        conf = compute_confidence(total)
        explanation = "; ".join(reasons)
        scored.append((song, total, conf, explanation))

    scored.sort(key=lambda x: x[1], reverse=True)

    results = scored[:k]

    if results:
        avg_conf = sum(r[2] for r in results) / len(results)
        logger.info("Top-%d avg confidence: %.2f for genre=%s, mood=%s",
                     k, avg_conf, user_prefs["genre"], user_prefs["mood"])
        for song, total, conf, _ in results:
            if conf < CONFIDENCE_MEDIUM:
                logger.warning("Low confidence (%.2f) for '%s' - match may be weak",
                               conf, song.get("title", "?"))

    return results
