"""
Test harness for FlowFinder 2.0.

Runs predefined user profiles through the recommendation pipeline and
reports pass/fail, confidence scores, and a summary table. This is a
standalone reliability check — run it with:

    python tests/test_harness.py
"""

import sys
import os

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.recommender import load_songs, recommend_songs, compute_confidence, confidence_level


def run_tests():
    songs = load_songs("data/songs.csv")

    test_cases = [
        {
            "name": "Chill Lo-Fi Listener",
            "prefs": {
                "genre": "lofi", "mood": "chill", "energy": 0.40,
                "valence": 0.60, "acousticness": 0.75, "tempo_bpm": 78,
            },
            "expected_top_genre": "lofi",
            "min_confidence": 0.7,
        },
        {
            "name": "Pop Happy Listener",
            "prefs": {
                "genre": "pop", "mood": "happy", "energy": 0.80,
                "valence": 0.85, "acousticness": 0.20, "tempo_bpm": 120,
            },
            "expected_top_genre": "pop",
            "min_confidence": 0.7,
        },
        {
            "name": "Country Sad Edge Case",
            "prefs": {
                "genre": "country", "mood": "sad", "energy": 0.95,
                "valence": 0.20, "acousticness": 0.50, "tempo_bpm": 100,
            },
            "expected_top_genre": "country",
            "min_confidence": 0.5,
        },
        {
            "name": "Nonexistent Genre (Graceful Degradation)",
            "prefs": {
                "genre": "reggaeton", "mood": "dreamy", "energy": 0.50,
                "valence": 0.50, "acousticness": 0.50, "tempo_bpm": 100,
            },
            "expected_top_genre": None,  # no expectation — genre doesn't exist
            "min_confidence": 0.0,       # expect low confidence, just verify no crash
        },
        {
            "name": "Metal Angry High Energy",
            "prefs": {
                "genre": "metal", "mood": "angry", "energy": 0.95,
                "valence": 0.25, "acousticness": 0.05, "tempo_bpm": 165,
            },
            "expected_top_genre": "metal",
            "min_confidence": 0.7,
        },
    ]

    results = []
    total_confidence = 0.0
    total_recs = 0

    print("\n" + "=" * 75)
    print("  FLOWFINDER 2.0 — TEST HARNESS")
    print("=" * 75)

    for tc in test_cases:
        recs = recommend_songs(tc["prefs"], songs, k=5)

        # --- Checks ---
        checks_passed = True
        failures = []

        # Check 1: returns exactly k results
        if len(recs) != 5:
            checks_passed = False
            failures.append(f"expected 5 results, got {len(recs)}")

        # Check 2: scores are in descending order
        scores = [r[1] for r in recs]
        if scores != sorted(scores, reverse=True):
            checks_passed = False
            failures.append("scores not in descending order")

        # Check 3: no negative scores
        if any(s < 0 for s in scores):
            checks_passed = False
            failures.append("negative score found")

        # Check 4: confidence values in [0, 1]
        confs = [r[2] for r in recs]
        if any(c < 0 or c > 1 for c in confs):
            checks_passed = False
            failures.append("confidence out of [0,1] range")

        # Check 5: top result genre matches expected (if specified)
        top_song = recs[0][0]
        top_conf = recs[0][2]
        if tc["expected_top_genre"] and top_song["genre"] != tc["expected_top_genre"]:
            checks_passed = False
            failures.append(f"expected top genre '{tc['expected_top_genre']}', got '{top_song['genre']}'")

        # Check 6: top confidence meets minimum threshold
        if top_conf < tc["min_confidence"]:
            checks_passed = False
            failures.append(f"top confidence {top_conf:.2f} below threshold {tc['min_confidence']}")

        avg_conf = sum(confs) / len(confs) if confs else 0
        total_confidence += sum(confs)
        total_recs += len(confs)

        status = "PASS" if checks_passed else "FAIL"
        results.append({
            "name": tc["name"],
            "status": status,
            "top_song": top_song["title"],
            "top_score": recs[0][1],
            "top_conf": top_conf,
            "avg_conf": avg_conf,
            "failures": failures,
        })

    # --- Summary Table ---
    print("\n  {:<40s} {:>6s} {:>8s} {:>8s}  {:<20s}".format(
        "Test Case", "Result", "Top Conf", "Avg Conf", "Top Song"))
    print("  " + "-" * 88)

    passed = 0
    for r in results:
        print("  {:<40s} {:>6s} {:>8.2f} {:>8.2f}  {:<20s}".format(
            r["name"], r["status"], r["top_conf"], r["avg_conf"], r["top_song"]))
        if r["failures"]:
            for f in r["failures"]:
                print(f"    -> {f}")
        if r["status"] == "PASS":
            passed += 1

    overall_avg = total_confidence / total_recs if total_recs else 0

    print("\n  " + "=" * 88)
    print(f"  {passed} out of {len(results)} tests passed")
    print(f"  Overall average confidence: {overall_avg:.2f}")
    print("  " + "=" * 88 + "\n")

    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.WARNING)
    sys.exit(run_tests())
