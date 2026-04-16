# FlowFinder 2.0 - System Architecture

```mermaid
flowchart TD
    subgraph Data Layer
        CSV[(songs.csv<br/>20 songs, 10 attributes)]
        LOAD[load_songs]
        CSV --> LOAD
    end

    subgraph Input Layer
        CLI_STATIC[Hardcoded Profiles<br/>python -m src.main]
        CLI_INTERACTIVE[Interactive CLI<br/>--interactive flag]
        GUARD[Input Guardrails<br/>type/range validation<br/>unknown genre/mood warnings]
        CLI_INTERACTIVE --> GUARD
    end

    subgraph Scoring Pipeline
        SCORE[score_song<br/>categorical + numerical<br/>weighted 0-10 scale]
        RANK[recommend_songs<br/>sort descending, top-k]
        CONF[compute_confidence<br/>score / max_score<br/>HIGH / MEDIUM / LOW]
        SCORE --> RANK --> CONF
    end

    subgraph Output Layer
        DISPLAY[CLI Display<br/>score bars, breakdowns]
        FLAG{confidence < 0.5?}
        WARN[WEAK MATCH flag]
        TIP[Adaptive Tip<br/>suggest broadening prefs]
        CONF --> FLAG
        FLAG -- LOW --> WARN --> DISPLAY
        FLAG -- HIGH/MEDIUM --> DISPLAY
        CONF --> TIP
    end

    subgraph Reliability & Testing
        LOG[Structured Logging<br/>every stage logged]
        PYTEST[pytest Suite<br/>6 unit tests]
        HARNESS[Test Harness<br/>5 predefined profiles<br/>pass/fail + confidence]
        HUMAN[Human Evaluation<br/>review output, model card]
    end

    LOAD --> SCORE
    CLI_STATIC --> SCORE
    GUARD --> SCORE

    LOG -.->|logs| LOAD
    LOG -.->|logs| SCORE
    LOG -.->|logs| RANK
    LOG -.->|logs| CONF

    PYTEST -.->|tests| SCORE
    PYTEST -.->|tests| CONF
    HARNESS -.->|tests| RANK
    HUMAN -.->|reviews| DISPLAY
```

## Component Summary

| Component | File | Purpose |
|---|---|---|
| Data loading | `src/recommender.py:load_songs()` | Parse CSV, cast types, log count |
| Scoring | `src/recommender.py:score_song()` | Weighted categorical + numerical scoring |
| Ranking | `src/recommender.py:recommend_songs()` | Sort, top-k, compute confidence |
| Confidence | `src/recommender.py:compute_confidence()` | Normalize score to 0-1, classify level |
| OOP interface | `src/recommender.py:Recommender` | Object-oriented wrapper for tests |
| CLI runner | `src/main.py` | Hardcoded profiles + argparse |
| Interactive CLI | `src/interactive.py` | User input with validation/guardrails |
| Unit tests | `tests/test_recommender.py` | 6 pytest tests for scoring + confidence |
| Test harness | `tests/test_harness.py` | 5-profile reliability check with summary |

## Data Flow

1. **songs.csv** is loaded and parsed into typed dictionaries
2. **User preferences** come from either hardcoded profiles or interactive input (with guardrails)
3. **score_song()** computes a 0-10 score per song using genre/mood match and energy/valence/acousticness/tempo closeness
4. **recommend_songs()** sorts all scores descending, selects top-k, and computes confidence for each
5. **Confidence level** (HIGH/MEDIUM/LOW) determines whether a result gets flagged as a weak match
6. **Adaptive tip** fires when average confidence is below 0.5, suggesting the user broaden preferences
7. **Logging** captures every stage; **tests** verify correctness at each layer
