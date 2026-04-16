# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**FlowFinder 2.0** (extended from FlowFinder 1.0)

---

## 2. Intended Use

This recommender suggests five songs from a small catalog based on a user's preferred genre, mood, energy level, and a few other audio traits. It assumes one fixed taste profile per user and does not learn or adapt over time.

In version 2.0, the system was extended with an integrated **reliability and testing system**. Each recommendation now includes a confidence score (0.0–1.0) that classifies the match strength as HIGH, MEDIUM, or LOW. The confidence level actively changes system behavior: low-confidence results are flagged as weak matches, and when average confidence drops below 0.5, the system suggests that the user broaden their preferences. An interactive CLI with input validation and guardrails was also added.

---

## 3. How the Model Works

Each song has six features the system cares about: genre, mood, energy, valence (how happy or sad it sounds), acousticness (acoustic vs. electronic texture), and tempo. A user profile sets a target value for each of these.

The system scores every song on a scale of 0 to 10. Genre and mood are yes-or-no checks. If the song's genre matches the user's favorite, it gets 3 points. If the mood matches, it gets 2 points. The remaining 5 points come from how close the song's numbers are to what the user wants. Energy matters most (up to 2.5 points), then valence and acousticness (1 point each), and finally tempo (half a point). After scoring all 20 songs, the system sorts them highest to lowest and returns the top five.

We expanded the starter logic by adding valence, acousticness, and tempo as scoring dimensions. The original version only used genre, mood, and energy.

In version 2.0, each recommendation is also assigned a confidence score computed as `score / 10.0`, clamped to [0.0, 1.0]. This confidence is classified into three levels: **HIGH** (>= 0.7), **MEDIUM** (0.5–0.7), and **LOW** (< 0.5). The classification feeds directly into the output logic - LOW confidence results are visually flagged, and if the average confidence of the top-5 results falls below 0.5, the system prints an adaptive suggestion to broaden preferences.

---

## 4. Data

The catalog contains 20 songs stored in a CSV file. There are 14 genres (pop, lofi, rock, jazz, ambient, electronic, hip-hop, r&b, country, classical, metal, folk, synthwave, and indie pop) and 11 moods (happy, chill, intense, focused, relaxed, moody, energetic, romantic, sad, nostalgic, and angry). Most genres have only one or two songs, so a genre match often narrows the field to a very small set.

We expanded the catalog from the original 10 songs to 20 to cover more variety. The dataset still skews toward Western genres and English-language music. Latin, African, Middle Eastern, and Asian music traditions are not represented. There is also no information about lyrics, language, or song length.

---

## 5. Strengths

The system works well when the user's preferences line up with genres that have multiple songs in the catalog. For example, a chill lo-fi listener gets strong results because there are three lofi tracks with different mood and energy profiles, giving the numeric scoring room to differentiate.

The scoring breakdown is fully transparent. Every recommendation comes with a line-by-line explanation showing exactly how many points each feature contributed. This makes it easy to understand why a song was picked and to spot when the logic does something unexpected.

The system also handles missing or unknown inputs gracefully. When we tested a user who asked for "reggaeton" (a genre not in the catalog), it did not crash or return empty results. It fell back to numeric closeness and still returned five songs, even though the recommendations lacked confidence.

---

## 6. Limitations and Bias

When we temporarily disabled the mood check, Focus Flow (mood: focused) jumped from #3 to #1 for a chill lo-fi listener. Midnight Coding and Library Rain, two songs whose "chill" mood had been the only thing keeping them ahead, both dropped. This shows that mood acts more like a blunt gate than a nuanced signal. Songs that match the mood label get a large bonus, while near-miss moods like "focused" or "relaxed" receive zero credit even though they feel similar to "chill" in practice.

The flip side is also a problem. Without mood, the system loses the ability to tell apart *why* a user wants lo-fi (to relax vs. to concentrate). Rankings collapse into pure number-matching, and folk, jazz, and ambient songs end up competing on equal footing with no context.

In the adversarial "High Energy + Sad" profile, disabling mood caused Elegy in D Minor (classical/sad) to fall out of the top 5 entirely. Storm Runner (rock/intense) replaced it. That swap makes sense by the numbers but not by feeling. A user looking for sad music would not want an intense rock track. The core weakness is that mood is too powerful when it matches and too brittle when it nearly matches, creating a filter bubble around exact mood labels while ignoring the emotional range between them.

---

## 7. Evaluation

We tested three user profiles. The first was a **Chill Lo-Fi Listener** as a baseline. The second was a **High Energy + Sad Mood** edge case with conflicting preferences. The third was a **Nonexistent Genre and Mood** edge case using "reggaeton" and "dreamy," labels that do not appear anywhere in the catalog. For each profile we ran the recommender twice: once with mood scoring on, and once with mood scoring off.

The baseline profile gave intuitive results. Midnight Coding and Library Rain ranked #1 and #2 with scores near 9.9 out of 10. The surprise came when we turned mood off. Focus Flow overtook both chill songs for #1 because its energy, acousticness, and tempo were actually a closer fit all along. The +2.0 mood bonus had been masking that.

In the High Energy + Sad profile, Broken Compass held #1 in both runs, but Elegy in D Minor dropped out without its mood bonus. It was replaced by Storm Runner, a track with better energy alignment but no emotional relevance to a sad-music listener.

The nonexistent-genre profile gave identical results in both runs. Since "dreamy" matched nothing, mood was already contributing zero before we disabled it. This served as a useful control to confirm our experiment was only changing one variable.

See [reflection.md](reflection.md) for a per-profile comparison of the mood-on vs. mood-off outputs.

---

## 8. Future Work

Replace the binary mood check with a similarity score. Moods like "chill," "relaxed," and "focused" should be treated as close neighbors instead of completely unrelated labels. One approach is to map moods onto a small number of axes (energy, positivity) and score the distance between them.

Add a diversity penalty so the top five results do not all come from the same genre or artist. Right now, if the catalog had five lofi tracks, a lofi listener could easily get all five back with nothing new to discover.

Support multiple taste profiles per user. A real listener might want high-energy pop for the gym and ambient chill for studying. The system could let users switch between saved profiles or blend them.

Expand the catalog with non-Western genres, different languages, and more songs per genre so that the numeric scoring has a larger pool to work with and recommendations feel less repetitive.

---

## 9. Limitations and Biases

- **Genre dominance**: Genre carries 30% of the maximum score (3 out of 10 points). A non-matching genre song needs near-perfect scores on every other dimension to compete with even a mediocre genre match. This creates a filter-bubble effect where a lofi listener will almost never see jazz or folk recommendations, even when those songs' energy and mood are a closer fit.
- **Mood rigidity**: Mood is a binary match (2 points or zero). "Chill" and "relaxed" feel nearly identical to a listener, but the system treats them as completely unrelated. This creates hard boundaries around mood labels that don't reflect how people actually experience music.
- **Western catalog bias**: All 20 songs represent Western genres and English-language music. Latin, African, Middle Eastern, and Asian music traditions are absent. The system cannot recommend what it does not contain, and this absence is itself a bias.
- **No discovery mechanism**: The system only rewards closeness to existing preferences. A user will never be surprised by a song from an unfamiliar genre, which is exactly how real-world filter bubbles form.
- **Small catalog**: With only 1–2 songs per genre, a genre match often pre-selects the winner before numerical scoring even begins.

---

## 10. Misuse Potential and Prevention

This system could be misused if deployed as a real recommendation engine without disclosing its limitations. Specifically:

- **Presenting low-confidence recommendations as authoritative**: Without the confidence flagging we built in v2.0, all five recommendations would appear equally valid, even when the system is essentially guessing. Prevention: the LOW confidence flag and adaptive tip are always shown.
- **Reinforcing filter bubbles**: A user who only sees genre-matched songs never discovers new music. Prevention: we document this as a known limitation and suggest adding diversity penalties in future work.
- **Cultural exclusion**: The Western-only catalog could make non-Western listeners feel their music doesn't exist or doesn't matter. Prevention: expand the catalog and acknowledge the gap in the model card.

The system is an educational simulation and should not be used as a production recommender. Its scoring logic is transparent by design, which helps users understand and question its decisions rather than accepting them blindly.

---

## 11. What Surprised Us While Testing Reliability

The most surprising finding was how cleanly the confidence scores separated good matches from bad ones without any tuning. We expected to need to adjust the HIGH/MEDIUM/LOW thresholds, but the natural clustering of scores made the initial thresholds (0.7 and 0.5) work immediately. Genre+mood matches consistently scored above 7.0 (confidence > 0.7), while mismatches clustered below 5.0 (confidence < 0.5).

The test harness also revealed that the "Country Sad Edge Case" - a profile with contradictory preferences (high energy + sad mood) - produced a top confidence of 0.82 but an average confidence of only 0.55. This means the system is confident about its #1 pick but uncertain about the rest, which is exactly the right behavior for a contradictory input. We didn't design for this; it emerged from the scoring structure.

Another surprise: the nonexistent genre test case (avg confidence 0.45) correctly triggered the adaptive tip, while the chill lo-fi case (avg confidence 0.77) did not. The confidence system accurately reflects catalog coverage without any explicit catalog-awareness logic.

---

## 12. AI Collaboration

### Helpful suggestion

Claude Code suggested using `dataclasses.asdict()` to bridge between the Song dataclass (used by the OOP interface) and the dictionary format (used by the functional `score_song()` function). This was cleaner than manually mapping fields and ensured that any future attribute additions would automatically flow through both interfaces.

### Flawed suggestion

Claude Code initially proposed implementing confidence scoring with a maximum score of 8.0 (because mood was disabled in v1.0's sensitivity experiment). This would have hard-coded an experimental state into the production logic, making the confidence scores meaningless once mood was re-enabled. We caught this during planning and corrected the max to 10.0 before implementation.

---

## 13. Personal Reflection

Building this system made the "filter bubble" idea feel concrete instead of abstract. It was easy to see how a small scoring rule (like a 2-point mood bonus) can quietly lock a user into a narrow slice of the catalog. Even with only 20 songs, the recommender kept surfacing the same few tracks for each profile while ignoring songs that a real person might enjoy.

The sensitivity experiment was the most revealing part. Removing one feature and watching the rankings shift showed that the system's confidence is fragile. Small weight changes produce big swings, which means the people who design these weights have a lot of hidden influence over what listeners hear. In a real music app with millions of songs, those design choices would be invisible to the user but would shape their entire listening experience.

Adding the confidence-driven reliability system in v2.0 changed my perspective on what "working" means for an AI system. A system that always returns results can feel functional, but a system that tells you when its results are unreliable is genuinely useful. The difference between FlowFinder 1.0 (which silently returned arbitrary results for unknown genres) and 2.0 (which flags those results as weak matches) is the difference between a system that hides its uncertainty and one that communicates it.

Using AI tools like Claude Code helped me explore the codebase efficiently and structure the extension. The most valuable contribution was in test design - Claude suggested edge cases (like extreme mismatches and perfect matches) that I wouldn't have thought to test. In our simple use case, we resorted to sorting to produce our top K recommendations. It made me realize that even simple algorithms like sorting can produce results that feel like intelligent recommendations when paired with thoughtful scoring logic and transparent confidence reporting.
