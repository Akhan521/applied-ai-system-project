# FlowFinder 2.0 - Project Todo

## Core Extension
- [ ] Re-enable mood scoring in recommender.py (restore +2.0 bonus)
- [ ] Implement Recommender.recommend() OOP method
- [ ] Implement Recommender.explain_recommendation() OOP method
- [ ] Add _song_to_dict() bridge method
- [ ] Add compute_confidence() function
- [ ] Add confidence-level classification (HIGH/MEDIUM/LOW)
- [ ] Add logging throughout pipeline (load_songs, score_song, recommend_songs)
- [ ] Integrate confidence into recommend_songs() return values

## Interactive CLI + Guardrails
- [ ] Create src/interactive.py with user input prompts
- [ ] Add input validation (type + range) for all numeric fields
- [ ] Add unknown genre/mood warnings
- [ ] Add graceful error handling (KeyboardInterrupt, ValueError, EOFError)
- [ ] Display confidence scores and levels in recommendation output
- [ ] Add --interactive flag to main.py via argparse
- [ ] Configure logging in main entry point
- [ ] Add adaptive suggestion when avg confidence < 0.5

## Test Harness
- [ ] Create tests/test_harness.py with 4-5 predefined test cases
- [ ] Check: correct k, descending scores, no negatives, confidence range
- [ ] Check: expected top genre for each test case
- [ ] Print pass/fail summary table with confidence scores
- [ ] Print aggregate results line
- [ ] Exit with appropriate code (0 or 1)

## Pytest Expansion
- [ ] Verify existing 2 tests pass with OOP implementation
- [ ] Add test_confidence_score_in_valid_range
- [ ] Add test_score_song_no_negative_scores
- [ ] Add test_input_validation for guardrails

## Architecture Diagram
- [ ] Create assets/ directory
- [ ] Create Mermaid diagram showing full system flow
- [ ] Include data flow, logging points, human/testing checkpoints
- [ ] Move screenshots from screenshots/ to assets/

## README Rewrite
- [ ] Identify original project (FlowFinder 1.0, Modules 1-3)
- [ ] Title and summary section
- [ ] Architecture overview referencing diagram
- [ ] Step-by-step setup instructions
- [ ] 2-3 sample interaction examples (interactive CLI)
- [ ] Design decisions and trade-offs
- [ ] Testing summary with pass/fail counts and confidence averages
- [ ] Reflection on AI and problem-solving
- [ ] Reliability testing description
- [ ] Loom video link placeholder
- [ ] Update all image paths to assets/

## Model Card Updates
- [ ] Update limitations and biases section
- [ ] Add misuse potential and prevention
- [ ] Add testing surprises section
- [ ] Add AI collaboration section (helpful + flawed examples)
- [ ] Ensure all reflection questions are answered

## Commits
- [ ] Make meaningful commits at each logical step
- [ ] Ensure commit messages describe the "why" not just the "what"
