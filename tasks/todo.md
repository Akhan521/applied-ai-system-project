# FlowFinder 2.0 - Project Todo

## Core Extension
- [x] Re-enable mood scoring in recommender.py (restore +2.0 bonus)
- [x] Implement Recommender.recommend() OOP method
- [x] Implement Recommender.explain_recommendation() OOP method
- [x] Add _song_to_dict() bridge method
- [x] Add compute_confidence() function
- [x] Add confidence-level classification (HIGH/MEDIUM/LOW)
- [x] Add logging throughout pipeline (load_songs, score_song, recommend_songs)
- [x] Integrate confidence into recommend_songs() return values

## Interactive CLI + Guardrails
- [x] Create src/interactive.py with user input prompts
- [x] Add input validation (type + range) for all numeric fields
- [x] Add unknown genre/mood warnings
- [x] Add graceful error handling (KeyboardInterrupt, ValueError, EOFError)
- [x] Display confidence scores and levels in recommendation output
- [x] Add --interactive flag to main.py via argparse
- [x] Configure logging in main entry point
- [x] Add adaptive suggestion when avg confidence < 0.5

## Test Harness
- [x] Create tests/test_harness.py with 5 predefined test cases
- [x] Check: correct k, descending scores, no negatives, confidence range
- [x] Check: expected top genre for each test case
- [x] Print pass/fail summary table with confidence scores
- [x] Print aggregate results line
- [x] Exit with appropriate code (0 or 1)

## Pytest Expansion
- [x] Verify existing 2 tests pass with OOP implementation
- [x] Add test_confidence_score_in_valid_range
- [x] Add test_confidence_level_classification
- [x] Add test_score_song_no_negative_scores
- [x] Add test_score_song_perfect_match

## Architecture Diagram
- [x] Create assets/ directory
- [x] Create Mermaid diagram showing full system flow
- [x] Include data flow, logging points, human/testing checkpoints
- [x] Move screenshots from screenshots/ to assets/

## README Rewrite
- [x] Identify original project (FlowFinder 1.0, Modules 1-3)
- [x] Title and summary section
- [x] Architecture overview referencing diagram
- [x] Step-by-step setup instructions
- [x] 3 sample interaction examples (high conf, low conf, test harness)
- [x] Design decisions and trade-offs
- [x] Testing summary with pass/fail counts and confidence averages
- [x] Reflection on AI and problem-solving
- [x] Reliability testing description
- [x] Loom video link placeholder
- [x] Update all image paths to assets/

## Model Card Updates
- [x] Update limitations and biases section
- [x] Add misuse potential and prevention
- [x] Add testing surprises section
- [x] Add AI collaboration section (helpful + flawed examples)
- [x] Ensure all reflection questions are answered

## Commits
- [x] Make meaningful commits at each logical step
- [x] Ensure commit messages describe the "why" not just the "what"
