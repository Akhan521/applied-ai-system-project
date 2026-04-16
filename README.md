# FlowFinder 2.0 - Music Recommender Simulation

## Original Project

**FlowFinder 1.0 - Music Recommender Simulation** was built as a content-based music recommender simulation. Its original goal was to represent songs and user taste profiles as data, design a weighted scoring rule that turns preferences into ranked recommendations, and evaluate what the system gets right and wrong. It used a 20-song CSV catalog with genre, mood, energy, valence, acousticness, and tempo as scoring features.

## Title and Summary

**FlowFinder 2.0** extends our original recommender with an integrated **reliability and testing system**. The system doesn't just score and rank songs - it now evaluates its own confidence in each recommendation and actively changes its behavior based on that assessment. Low-confidence results are flagged as weak matches, and when overall confidence drops below a threshold, the system suggests that users broaden their preferences. This makes the AI's uncertainty transparent rather than hidden.

The extension also adds an interactive CLI with input guardrails, structured logging throughout the pipeline, a standalone test harness, and an expanded test suite - turning the project from a static demonstration into a system that can be meaningfully tested, debugged, and evaluated.

---

## Architecture Overview

The system flows through four layers: **data loading**, **input handling** (with guardrails), **scoring pipeline** (with confidence classification), and **output** (with adaptive behavior). Logging captures every stage, and testing validates correctness at each layer.

See the full architecture diagram with component table in [assets/architecture.md](assets/architecture.md).

```
songs.csv → load_songs() → score_song() → recommend_songs() → confidence_level()
                                ↑                                      ↓
                         User preferences              HIGH → display normally
                         (hardcoded or                  MEDIUM → display normally
                          interactive CLI               LOW → flag as WEAK MATCH
                          with guardrails)              avg < 0.5 → suggest broadening
```

**Key components:**

| Component | File | Purpose |
|---|---|---|
| Scoring engine | `src/recommender.py` | Weighted categorical + numerical scoring (0–10 scale) |
| Confidence system | `src/recommender.py` | Normalize scores to 0–1, classify HIGH/MEDIUM/LOW |
| CLI runner | `src/main.py` | Hardcoded profiles + `--interactive` flag |
| Interactive mode | `src/interactive.py` | User input with type/range validation and guardrails |
| Unit tests | `tests/test_recommender.py` | 6 pytest tests for scoring, confidence, and OOP interface |
| Test harness | `tests/test_harness.py` | 5-profile reliability check with pass/fail summary |

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/Akhan521/applied-ai-system-project.git
cd applied-ai-system-project
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Activate it:
.venv\Scripts\activate         # Windows
source .venv/bin/activate      # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the recommender

```bash
# Run with 3 hardcoded profiles (baseline + 2 edge cases)
python -m src.main

# Run in interactive mode - enter your own preferences
python -m src.main --interactive
```

### 5. Run tests

```bash
# Unit tests (6 tests)
pytest tests/test_recommender.py -v

# Test harness (5 predefined profiles with pass/fail reporting)
python tests/test_harness.py
```

---

## Sample Interactions

### Example 1: Chill Lo-Fi Listener (HIGH confidence)

**Input:** Genre: lofi, Mood: chill, Energy: 0.40, Valence: 0.60, Acousticness: 0.75, Tempo: 78 bpm

**AI Output:**

```
============================================================
  PROFILE: Chill Lo-Fi Listener
============================================================
  Genre: lofi          Mood: chill
  Energy: 0.40         Valence: 0.60
  Acousticness: 0.75   Tempo: 78 bpm
============================================================

  TOP 5 RECOMMENDATIONS (out of 20 songs)
------------------------------------------------------------

  #1  Midnight Coding
       Artist: LoRoom  |  Genre: lofi  |  Mood: chill
       Score:  9.87 / 10.00  [#############################-]
       Confidence: 0.99 [HIGH]
       Breakdown:
         - genre matched (lofi): +3.00
         - mood matched (chill): +2.00
         - energy closeness (0.42 vs 0.40): +2.45
         - valence closeness (0.56 vs 0.60): +0.96
         - acousticness closeness (0.71 vs 0.75): +0.96
         - tempo closeness (78 vs 78 bpm): +0.50

  #2  Library Rain
       Artist: Paper Lanterns  |  Genre: lofi  |  Mood: chill
       Score:  9.74 / 10.00  [#############################-]
       Confidence: 0.97 [HIGH]
       Breakdown:
         - genre matched (lofi): +3.00
         - mood matched (chill): +2.00
         - energy closeness (0.35 vs 0.40): +2.38
         - valence closeness (0.60 vs 0.60): +1.00
         - acousticness closeness (0.86 vs 0.75): +0.89
         - tempo closeness (72 vs 78 bpm): +0.47

  #3  Focus Flow
       Artist: LoRoom  |  Genre: lofi  |  Mood: focused
       Score:  7.95 / 10.00  [#######################-------]
       Confidence: 0.80 [HIGH]
       Breakdown:
         - genre matched (lofi): +3.00
         - mood mismatch (focused != chill): +0.00
         - energy closeness (0.40 vs 0.40): +2.50
         - valence closeness (0.59 vs 0.60): +0.99
         - acousticness closeness (0.78 vs 0.75): +0.97
         - tempo closeness (80 vs 78 bpm): +0.49

  #4  Spacewalk Thoughts
       Artist: Orbit Bloom  |  Genre: ambient  |  Mood: chill
       Score:  6.40 / 10.00  [###################-----------]
       Confidence: 0.64 [MEDIUM]
       Breakdown:
         - genre mismatch (ambient != lofi): +0.00
         - mood matched (chill): +2.00
         - energy closeness (0.28 vs 0.40): +2.20
         - valence closeness (0.65 vs 0.60): +0.95
         - acousticness closeness (0.92 vs 0.75): +0.83
         - tempo closeness (60 vs 78 bpm): +0.42

  #5  Coffee Shop Stories
       Artist: Slow Stereo  |  Genre: jazz  |  Mood: relaxed
       Score:  4.62 / 10.00  [#############-----------------]
       Confidence: 0.46 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (jazz != lofi): +0.00
         - mood mismatch (relaxed != chill): +0.00
         - energy closeness (0.37 vs 0.40): +2.42
         - valence closeness (0.71 vs 0.60): +0.89
         - acousticness closeness (0.89 vs 0.75): +0.86
         - tempo closeness (90 vs 78 bpm): +0.44

============================================================
```

The system is highly confident for the top 3 results because the user's preferences closely match multiple lofi tracks in the catalog. Both genre and mood match, and the numerical features (energy, tempo) are very close. The #5 result (Coffee Shop Stories) is flagged as a WEAK MATCH because it misses on both genre and mood, dropping its confidence to 0.46.

### Example 2: Nonexistent Genre (LOW confidence - adaptive tip)

**Input:** Genre: reggaeton, Mood: dreamy, Energy: 0.50, Valence: 0.50, Acousticness: 0.50, Tempo: 100 bpm

**AI Output:**

```
============================================================
  PROFILE: EDGE: Nonexistent Genre & Mood
============================================================
  Genre: reggaeton     Mood: dreamy
  Energy: 0.50         Valence: 0.50
  Acousticness: 0.50   Tempo: 100 bpm
============================================================

  TOP 5 RECOMMENDATIONS (out of 20 songs)
------------------------------------------------------------

  #1  Late Night Texts
       Artist: Velvet Pulse  |  Genre: r&b  |  Mood: romantic
       Score:  4.62 / 10.00  [#############-----------------]
       Confidence: 0.46 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (r&b != reggaeton): +0.00
         - mood mismatch (romantic != dreamy): +0.00
         - energy closeness (0.52 vs 0.50): +2.45
         - valence closeness (0.73 vs 0.50): +0.77
         - acousticness closeness (0.42 vs 0.50): +0.92
         - tempo closeness (96 vs 100 bpm): +0.48

  #2  Ghost of Highway 9
       Artist: Hollow Pine  |  Genre: country  |  Mood: nostalgic
       Score:  4.62 / 10.00  [#############-----------------]
       Confidence: 0.46 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (country != reggaeton): +0.00
         - mood mismatch (nostalgic != dreamy): +0.00
         - energy closeness (0.51 vs 0.50): +2.48
         - valence closeness (0.40 vs 0.50): +0.90
         - acousticness closeness (0.76 vs 0.50): +0.74
         - tempo closeness (100 vs 100 bpm): +0.50

  #3  Silk and Smoke
       Artist: Velvet Pulse  |  Genre: r&b  |  Mood: relaxed
       Score:  4.59 / 10.00  [#############-----------------]
       Confidence: 0.46 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (r&b != reggaeton): +0.00
         - mood mismatch (relaxed != dreamy): +0.00
         - energy closeness (0.47 vs 0.50): +2.42
         - valence closeness (0.68 vs 0.50): +0.82
         - acousticness closeness (0.38 vs 0.50): +0.88
         - tempo closeness (92 vs 100 bpm): +0.46

  #4  Midnight Coding
       Artist: LoRoom  |  Genre: lofi  |  Mood: chill
       Score:  4.43 / 10.00  [#############-----------------]
       Confidence: 0.44 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (lofi != reggaeton): +0.00
         - mood mismatch (chill != dreamy): +0.00
         - energy closeness (0.42 vs 0.50): +2.30
         - valence closeness (0.56 vs 0.50): +0.94
         - acousticness closeness (0.71 vs 0.50): +0.79
         - tempo closeness (78 vs 100 bpm): +0.40

  #5  Focus Flow
       Artist: LoRoom  |  Genre: lofi  |  Mood: focused
       Score:  4.29 / 10.00  [############------------------]
       Confidence: 0.43 [LOW]  ** WEAK MATCH **
       Breakdown:
         - genre mismatch (lofi != reggaeton): +0.00
         - mood mismatch (focused != dreamy): +0.00
         - energy closeness (0.40 vs 0.50): +2.25
         - valence closeness (0.59 vs 0.50): +0.91
         - acousticness closeness (0.78 vs 0.50): +0.72
         - tempo closeness (80 vs 100 bpm): +0.41

  --------------------------------------------------------
  TIP: Your preferences may not match our catalog well.
  Try broadening your genre or mood for better results.
  --------------------------------------------------------

============================================================
```

When no genre or mood matches exist in the catalog, every song receives +0 for both categorical features, capping the theoretical max at 5.0. All 5 results are flagged as WEAK MATCH, and the average confidence (0.45) falls below the 0.5 threshold, triggering the adaptive tip suggesting the user broaden their preferences.

### Example 3: Test Harness Output

```
===========================================================================
  FLOWFINDER 2.0 - TEST HARNESS
===========================================================================

  Test Case                                Result Top Conf Avg Conf  Top Song
  ----------------------------------------------------------------------------------------
  Chill Lo-Fi Listener                       PASS     0.99     0.77  Midnight Coding
  Pop Happy Listener                         PASS     0.99     0.70  Sunrise City
  Country Sad Edge Case                      PASS     0.82     0.55  Broken Compass
  Nonexistent Genre (Graceful Degradation)   PASS     0.46     0.45  Late Night Texts
  Metal Angry High Energy                    PASS     0.99     0.55  Rust and Roses

  ========================================================================================
  5 out of 5 tests passed
  Overall average confidence: 0.60
  ========================================================================================
```

---

## Design Decisions

### Why confidence scoring as the AI feature

We chose **Reliability/Testing System** over RAG or agentic workflows because it integrates most naturally with a rule-based recommender. The confidence system isn't a bolt-on metric - it actively changes system behavior by flagging weak matches and suggesting preference adjustments. This makes the system's uncertainty transparent, which is the core challenge in any recommendation system.

### Why confidence = score / max_score

This is the simplest meaningful metric: it answers "how close was this song to a perfect match?" A song scoring 9.87/10.00 gives confidence 0.99, while one scoring 4.62/10.00 gives 0.46. The thresholds (HIGH >= 0.7, MEDIUM >= 0.5, LOW < 0.5) were chosen based on where the scoring naturally clusters - genre+mood matches consistently score above 7.0, while mismatches fall below 5.0.

### Why guardrails warn but don't block

Unknown genres like "reggaeton" aren't rejected - the system handles them gracefully by falling back to numerical scoring. Blocking unknown inputs would be unnecessarily restrictive. Instead, we warn the user and let the confidence system communicate that the results are uncertain.

### Why re-enable mood scoring

Mood was disabled in v1.0 for a sensitivity experiment. The experiment findings (documented in [reflection.md](reflection.md)) showed that disabling mood collapses rankings into pure number-matching, losing emotional context. We re-enabled it for v2.0 because the trade-off favors having mood - even with its rigidity - over not having it.

### Weight allocation trade-offs

Genre gets 30% of the score ceiling because it's the strongest signal for sonic identity. This creates a filter-bubble effect (a lofi listener rarely sees jazz), which is a documented limitation. We chose to keep this weight because reducing genre importance made recommendations feel arbitrary in testing.

---

## Testing Summary

### Automated Tests (pytest)

6 out of 6 tests passed:

| Test | What it verifies |
|---|---|
| `test_recommend_returns_songs_sorted_by_score` | OOP interface returns correct ranking |
| `test_explain_recommendation_returns_non_empty_string` | Explanations are generated properly |
| `test_confidence_score_in_valid_range` | Confidence clamped to [0.0, 1.0] |
| `test_confidence_level_classification` | HIGH/MEDIUM/LOW thresholds work correctly |
| `test_score_song_no_negative_scores` | No negative scores even with extreme mismatches |
| `test_score_song_perfect_match` | Perfect match scores exactly 10.0 |

### Test Harness (reliability check)

5 out of 5 tests passed. Confidence scores averaged 0.60 overall. The system struggled most with the nonexistent genre test case (avg confidence 0.45) but degraded gracefully - no crashes, no negative scores, and the adaptive tip correctly identified the weak match situation.

### Logging

Structured logging at INFO and DEBUG levels captures every stage: song loading, individual scoring decisions, aggregate confidence, and low-confidence warnings. This makes debugging transparent - you can trace exactly why a song was recommended.

### Human Evaluation

Manual review of the 3 hardcoded profiles confirmed that recommendations are intuitively reasonable when genre/mood match (the lo-fi profile gets lo-fi songs) and that the confidence system correctly identifies and flags edge cases (nonexistent genre, contradictory preferences).

---

## Reflection

Building FlowFinder 2.0 reinforced that AI reliability isn't about making the system always right - it's about making the system honest about when it's wrong. The confidence scoring extension is conceptually simple (divide score by maximum), but its integration into the recommendation pipeline transforms user experience: instead of presenting all recommendations with equal authority, the system now distinguishes between "I'm sure about this" and "I'm guessing."

The most surprising finding was how clearly the confidence scores separate good matches from weak ones. There's a natural gap between HIGH confidence (genre+mood match, >0.7) and LOW confidence (no categorical match, <0.5). The scoring weights, which were designed for ranking, accidentally create a useful reliability signal.

The test harness revealed that edge cases (contradictory preferences, nonexistent genres) produce consistently low confidence - exactly the behavior you'd want from a self-aware system. This wasn't something we designed for; it emerged from the structure of the scoring formula itself.

---

## Video Walkthrough

[Watch the FlowFinder 2.0 demo walkthrough](https://drive.google.com/file/d/1161wxm91uk3n1Cq_UCnKBpowhmjaiLMF/view?usp=sharing)

---

## Further Reading

- [Model Card](model_card.md) - Full documentation of capabilities, limitations, and biases
- [Reflection](reflection.md) - Mood sensitivity experiment findings
- [Architecture Diagram](assets/architecture.md) - System data flow with Mermaid diagram
