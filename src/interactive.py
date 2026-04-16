"""
Interactive CLI for FlowFinder 2.0.

Lets users enter their own taste preferences and get recommendations
with confidence scoring, input validation, and guardrails.
"""

import logging

try:
    from recommender import (load_songs, recommend_songs, confidence_level,
                             CONFIDENCE_MEDIUM)
except ModuleNotFoundError:
    from src.recommender import (load_songs, recommend_songs, confidence_level,
                                 CONFIDENCE_MEDIUM)

logger = logging.getLogger(__name__)

KNOWN_GENRES = {"pop", "lofi", "rock", "jazz", "ambient", "electronic",
                "hip-hop", "r&b", "country", "classical", "metal", "folk",
                "synthwave", "indie pop"}
KNOWN_MOODS = {"happy", "chill", "intense", "focused", "relaxed", "moody",
               "energetic", "romantic", "sad", "nostalgic", "angry"}


def _prompt_string(prompt: str, known_values: set, field_name: str) -> str:
    """Prompt for a string value with unknown-value warning."""
    while True:
        value = input(prompt).strip().lower()
        if not value:
            print(f"  [!] {field_name} cannot be empty. Try again.")
            continue
        if value not in known_values:
            print(f"  [!] '{value}' is not in our catalog. Results may be weak.")
            logger.warning("User entered unknown %s: '%s'", field_name, value)
        return value


def _prompt_float(prompt: str, lo: float, hi: float, field_name: str) -> float:
    """Prompt for a float within [lo, hi] with validation."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print(f"  [!] Please enter a number for {field_name}.")
            continue
        if value < lo or value > hi:
            print(f"  [!] {field_name} must be between {lo} and {hi}.")
            continue
        return value


def run_interactive() -> None:
    """Main interactive loop."""
    songs = load_songs("data/songs.csv")

    print("\n" + "=" * 60)
    print("  FLOWFINDER 2.0 - Interactive Mode")
    print("=" * 60)
    print(f"  Available genres: {', '.join(sorted(KNOWN_GENRES))}")
    print(f"  Available moods:  {', '.join(sorted(KNOWN_MOODS))}")
    print("=" * 60)

    while True:
        try:
            print("\n  Enter your preferences below.\n")

            genre = _prompt_string("  Genre: ", KNOWN_GENRES, "genre")
            mood = _prompt_string("  Mood: ", KNOWN_MOODS, "mood")
            energy = _prompt_float("  Energy (0.0–1.0): ", 0.0, 1.0, "energy")
            valence = _prompt_float("  Valence (0.0–1.0): ", 0.0, 1.0, "valence")
            acousticness = _prompt_float("  Acousticness (0.0–1.0): ", 0.0, 1.0, "acousticness")
            tempo = _prompt_float("  Tempo BPM (40–200): ", 40, 200, "tempo")

            prefs = {
                "genre": genre,
                "mood": mood,
                "energy": energy,
                "valence": valence,
                "acousticness": acousticness,
                "tempo_bpm": tempo,
            }

            logger.info("Interactive query: %s", prefs)

            recommendations = recommend_songs(prefs, songs, k=5)

            print("\n" + "-" * 60)
            print(f"  TOP {len(recommendations)} RECOMMENDATIONS")
            print("-" * 60)

            confidences = []
            for rank, (song, score, conf, explanation) in enumerate(recommendations, start=1):
                level = confidence_level(conf)
                confidences.append(conf)
                bar_length = int(score / 10 * 30)
                bar = "#" * bar_length + "-" * (30 - bar_length)

                flag = ""
                if level == "LOW":
                    flag = "  ** WEAK MATCH **"

                print(f"\n  #{rank}  {song['title']}")
                print(f"       Artist: {song['artist']}  |  Genre: {song['genre']}  |  Mood: {song['mood']}")
                print(f"       Score:  {score:.2f} / 10.00  [{bar}]")
                print(f"       Confidence: {conf:.2f} [{level}]{flag}")
                print(f"       Breakdown:")
                for reason in explanation.split("; "):
                    print(f"         - {reason}")

            if confidences:
                avg_conf = sum(confidences) / len(confidences)
                if avg_conf < CONFIDENCE_MEDIUM:
                    print("\n  " + "-" * 56)
                    print("  TIP: Your preferences may not match our catalog well.")
                    print("  Try broadening your genre or mood for better results.")
                    print("  " + "-" * 56)

            print("\n" + "-" * 60)
            again = input("\n  Try another profile? (y/n): ").strip().lower()
            if again != "y":
                print("\n  Thanks for using FlowFinder! Goodbye.")
                break

        except KeyboardInterrupt:
            print("\n\n  Interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\n  End of input. Goodbye!")
            break
