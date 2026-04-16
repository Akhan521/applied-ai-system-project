"""
Command line runner for FlowFinder 2.0 - Music Recommender Simulation.

Usage:
    python -m src.main               # run 3 hardcoded profiles
    python -m src.main --interactive  # enter your own preferences
"""

import argparse
import logging

try:
    from recommender import load_songs, recommend_songs, compute_confidence, confidence_level, CONFIDENCE_MEDIUM
except ModuleNotFoundError:
    from src.recommender import load_songs, recommend_songs, compute_confidence, confidence_level, CONFIDENCE_MEDIUM


def print_profile(label: str, prefs: dict, songs: list) -> None:
    """Print a single user profile and its top-5 recommendations with confidence."""
    print("\n" + "=" * 60)
    print(f"  PROFILE: {label}")
    print("=" * 60)
    print(f"  Genre: {prefs['genre']:<12s}  Mood: {prefs['mood']}")
    print(f"  Energy: {prefs['energy']:<11.2f}  Valence: {prefs['valence']:.2f}")
    print(f"  Acousticness: {prefs['acousticness']:<5.2f}  Tempo: {prefs['tempo_bpm']:.0f} bpm")
    print("=" * 60)

    recommendations = recommend_songs(prefs, songs, k=5)

    print(f"\n  TOP {len(recommendations)} RECOMMENDATIONS (out of {len(songs)} songs)")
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

    # Adaptive suggestion when average confidence is low
    if confidences:
        avg_conf = sum(confidences) / len(confidences)
        if avg_conf < CONFIDENCE_MEDIUM:
            print("\n  " + "-" * 56)
            print("  TIP: Your preferences may not match our catalog well.")
            print("  Try broadening your genre or mood for better results.")
            print("  " + "-" * 56)

    print("\n" + "=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(description="FlowFinder 2.0 Music Recommender")
    parser.add_argument("--interactive", action="store_true",
                        help="Launch interactive mode to enter your own preferences")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
    )

    if args.interactive:
        try:
            from interactive import run_interactive
        except ModuleNotFoundError:
            from src.interactive import run_interactive
        run_interactive()
        return

    songs = load_songs("data/songs.csv")

    profiles = {
        "Chill Lo-Fi Listener": {
            "genre": "lofi",
            "mood": "chill",
            "energy": 0.40,
            "valence": 0.60,
            "acousticness": 0.75,
            "tempo_bpm": 78,
            "likes_acoustic": True,
        },
        "EDGE: High Energy + Sad Mood": {
            "genre": "country",
            "mood": "sad",
            "energy": 0.95,
            "valence": 0.20,
            "acousticness": 0.50,
            "tempo_bpm": 100,
            "likes_acoustic": True,
        },
        "EDGE: Nonexistent Genre & Mood": {
            "genre": "reggaeton",
            "mood": "dreamy",
            "energy": 0.50,
            "valence": 0.50,
            "acousticness": 0.50,
            "tempo_bpm": 100,
            "likes_acoustic": True,
        },
    }

    for label, prefs in profiles.items():
        print_profile(label, prefs, songs)


if __name__ == "__main__":
    main()
