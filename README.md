# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

This version builds a content-based music recommender that scores every song in an 18-song catalog against a user's taste profile and returns the top matches. The user provides four preferences — favorite genre, favorite mood, a target energy level, and whether they prefer acoustic or electronic sound — and the system awards points to each song based on how closely it matches those preferences. Songs below a minimum score are filtered out, results are sorted from best match to worst, and a diversity rule ensures no single artist dominates the recommendations. Two implementations are provided: an object-oriented class for structured use and a functional API for quick testing from the command line.

---

## How The System Works

Real-world music platforms like Spotify and YouTube rely on two complementary ideas to figure out what you might want to hear next. The first is collaborative filtering — the platform looks at the listening habits of millions of users and finds people whose taste overlaps with yours, then surfaces songs they loved that you haven't heard yet. The second is content-based filtering — instead of relying on other people, the system analyzes the properties of the songs themselves, things like tempo, energy, mood, and genre, and finds songs that closely match the attributes of music you already enjoy.

This simulation focuses on content-based filtering because we are working with a small dataset of ten songs and no behavioral history — there are no play counts, skips, or likes to learn from. The recommender scores every song against what you told us you like: your preferred genre carries the most weight because it is the most stable part of your taste over time, followed by your preferred mood which captures the feeling you want right now, then energy level which is measured numerically and scored by how close the song's intensity is to your target, and finally whether you prefer acoustic or electronic sound as a fine-grain tie-breaker. Songs are then ranked from highest to lowest score and filtered so that only genuinely relevant results are returned.

### Song features this simulation uses

Each `Song` object carries ten fields. The following are actively used in scoring:

- **genre** — the musical category of the song, such as pop, lofi, rock, or jazz. This is the strongest signal: a mismatch here heavily reduces the score.
- **mood** — the emotional tone, such as happy, chill, intense, or focused. Reflects the context or activity the song suits.
- **energy** — a number from 0.0 to 1.0 representing how intense or active the song feels. Scored by linear distance from the user's target energy level.
- **acousticness** — a number from 0.0 to 1.0 indicating how acoustic versus electronic the song is. Matched against the user's acoustic preference.
- **tempo_bpm** — beats per minute (60–152 in this dataset). Present in each song but not directly scored because the UserProfile has no target tempo field. It is correlated with energy and captured indirectly through that score.
- **valence** and **danceability** — positivity and dancefloor suitability scores. Available in the dataset but not yet used in scoring; reserved for future improvements.

### UserProfile fields this simulation uses

The `UserProfile` stores four pieces of information about the listener:

- **favorite_genre** — the genre the user most wants to hear, used as the primary filter.
- **favorite_mood** — the emotional tone the user is looking for right now, used as the secondary filter.
- **target_energy** — a number from 0.0 to 1.0 representing the intensity level the user wants. Used to score songs by how close their energy is to this value.
- **likes_acoustic** — a true or false flag indicating whether the user prefers acoustic or electronic sound. Used as a fine-grain tie-breaker in the final score.

### Algorithm Recipe

The scoring system awards points to each song based on how well it matches the user's profile. Every song in the catalog is evaluated individually, scored out of a maximum of 5.0 points, and then ranked from highest to lowest.

| Rule | Points | How it works |
|------|--------|-------------|
| Genre match | +2.0 | Exact match between the song's genre and the user's favorite genre. All-or-nothing — no partial credit. |
| Mood match | +1.5 | Exact match between the song's mood and the user's favorite mood. All-or-nothing. |
| Energy proximity | 0.0 – +1.0 | Continuous score using linear distance: `(1.0 - abs(song.energy - user.target_energy)) × 1.0`. A perfect energy match gives the full point; songs far from the target give close to zero. |
| Acoustic preference | 0.0 – +0.5 | If the user prefers acoustic sound, the song's acousticness value is multiplied by 0.5. If they prefer electronic, the inverse is used: `(1.0 - acousticness) × 0.5`. This acts as a fine-grain tie-breaker. |

Songs that score below 0.5 points are discarded entirely — they match nothing meaningful. After scoring, results are sorted by score descending, with ties broken by whichever song's energy is closest to the user's target. A diversity rule then ensures no single artist dominates the list.

### Data Flow Diagram

```mermaid
flowchart TD
    A["📋 User Preferences
    ───────────────
    genre: rock
    mood: intense
    energy: 0.9
    likes_acoustic: false"]

    B["🗂️ data/songs.csv
    ───────────────
    18 songs
    load_songs()"]

    A --> C
    B --> C

    C["🔁 Score Every Song
    for song in catalog"]

    C --> D["🎯 Apply Scoring Recipe
    ───────────────────
    +2.0  genre match?
    +1.5  mood match?
    +1.0  energy proximity
    +0.5  acoustic match?
    ───────────────────
    max = 5.0 pts"]

    D --> E{Score >= 0.5?}

    E -->|No — discard| F["🗑️ Filtered Out
    not relevant enough"]

    E -->|Yes — keep| G["✅ Candidate Song
    song + score"]

    G --> H["📊 Sort by Score
    highest first
    tie-break: energy closeness"]

    H --> I["🎨 Artist Diversity
    one song per artist
    fill slots if needed"]

    I --> J["🏆 Top K Results
    ──────────────────
    song title
    score out of 5.0
    explanation text"]
```

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

### Sample Output

**Default profile** — `genre=pop | mood=happy | energy=0.7 | acoustic=no`

![Pop/happy profile — default CLI output](terminal.png)

---

**Standard profiles — High-Energy Pop, Chill Lofi, Deep Intense Rock**

![Standard profiles run 1](Screenshot%202026-04-15%20at%2012.38.32%20AM.png)

![Standard profiles run 2](Screenshot%202026-04-15%20at%2012.38.43%20AM.png)

![Standard profiles run 3](Screenshot%202026-04-15%20at%2012.38.54%20AM.png)

---

**Adversarial / edge case profiles**

![Edge case profiles run 1](Screenshot%202026-04-15%20at%2012.39.06%20AM.png)

![Edge case profiles run 2](Screenshot%202026-04-15%20at%2012.39.16%20AM.png)

---

## Experiments You Tried

**Experiment 1 — Specific vs. generic user profile**
We tested three profiles against the same catalog: a rock listener (genre=rock, mood=intense, energy=0.9), a lofi listener (genre=lofi, mood=chill, energy=0.4), and an ambiguous listener (genre=pop, mood=happy, energy=0.7). The rock and lofi profiles produced clear, confident rankings — the top song scored near 5.0 and the opposing style was filtered out entirely. The ambiguous pop profile produced weak results: both rock and lofi songs hovered near the 0.5 threshold with almost no separation between them, confirming that the system depends heavily on a specific genre signal to work well.

**Experiment 2 — What happens when genre and mood conflict**
The song "Gym Hero" (genre=pop, mood=intense) was tested against a pop/happy user. It earned 2.0 genre points but 0 mood points, landing it in second place behind "Sunrise City" which matched both. This showed that a genre match alone is not enough to top the list — mood acts as a meaningful secondary filter.

**Experiment 3 — Artist diversity rule**
Before adding the diversity fallback, the test suite failed because both test songs shared the artist name "Test Artist" and the diversity rule removed one of them, returning only 1 result instead of 2. After updating the rule to fill remaining slots when unique artists run out, both tests passed. This revealed that strict diversity rules can backfire on small catalogs and need a fallback.

**Experiment 4 — Catalog expansion**
The original starter catalog had 10 songs across 7 genres and 6 moods. After expanding to 18 songs we added 8 new genres (r&b, classical, hip-hop, country, edm, metal, reggae, blues) and 8 new moods (romantic, peaceful, confident, nostalgic, euphoric, angry, uplifting, melancholic). Testing the rock listener profile after expansion still returned Storm Runner at the top (4.94 points), confirming the scoring logic held up with a larger and more diverse catalog.

---

## Limitations and Risks

**Known limitations of this version:**

- The catalog has only 18 songs. Any user whose preferred genre or mood is not represented will receive weak or no recommendations, since genre and mood together account for 70% of the maximum score.
- Genre carries 40% of the total score on its own. A user who lists "pop" will almost never receive a jazz or blues song in their results, even when that song's mood and energy are a near-perfect match. The system prioritizes staying in your lane over discovering something new.
- Mood matching is all-or-nothing. "Relaxed" and "chill" are treated as completely different moods even though listeners often use them interchangeably. This creates invisible gaps in the recommendations.
- Tempo, valence, and danceability are stored in every song record but contribute nothing to the score. A dark, aggressive metal song and a bright, euphoric EDM song can score identically for the same user if their genre, mood, energy, and acousticness values happen to align.
- The system has no memory. Every run starts fresh. It cannot learn that you skipped a song, replayed a track, or that your taste shifts between morning and evening. A real recommender would update your profile continuously from these signals.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this

Building this system made it clear that a recommender is not discovering what you like — it is measuring how closely a song matches the labels you gave it. The moment you type "rock" into a profile, you are not expressing a preference so much as drawing a boundary. The scoring system then enforces that boundary with full weight every single time. What felt like intelligent matching during design turned out to be a precise but rigid lookup: genre first, mood second, then a small margin for energy and acousticness. Real platforms like Spotify invest heavily in making those boundaries softer and more contextual, which is exactly why their recommendations can surprise you while ours cannot.

The bias question was the most revealing part. Every weight we assigned was a choice about whose taste the system serves best. A user with a well-defined single genre gets confident, high-scoring recommendations. A user who genuinely moves between genres — someone who listens to jazz in the morning and hip-hop at night — would get mediocre results from every profile because the system can only hold one genre at a time. That is not a bug we can fix by tuning numbers; it is a structural limitation of how we chose to represent a person. Any system that reduces a human listener to four fields will inevitably flatten real taste into something simpler and less fair.


---

## 7. `model_card_template.md`

# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

**TasteMatch 1.0** — a content-based music recommender that scores songs against a user's stated taste profile and returns the top-k best matches from an 18-song catalog.

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

This system scores every song in an 18-song catalog against a user's taste profile and returns the top-k recommendations along with a plain-language explanation for each result. It is intended as a classroom simulation to demonstrate how content-based filtering works — not for production use or real listeners. It is built for students learning how recommendation algorithms turn structured data into ranked outputs.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider

  Each song is evaluated on four of its ten available attributes: genre (the musical category, like rock or lofi), mood (the emotional tone, like chill or intense), energy level (a 0.0–1.0 number representing how intense or active the song feels), and acousticness (how acoustic versus electronic the sound is). Tempo, valence, and danceability are stored in the dataset but not yet used in scoring.

- What information about the user does it use

  The system uses four pieces of information the user provides: their favorite genre, their favorite mood, a target energy level between 0.0 and 1.0, and a simple yes or no for whether they prefer acoustic or electronic sound.

- How does it turn those into a number

  Each song starts at zero and earns points based on how closely it matches the user. A genre match adds 2.0 points. A mood match adds 1.5 points. Energy closeness adds up to 1.0 point on a sliding scale — a near-perfect match earns the full point while a song far from the target earns almost nothing. The acoustic preference adds up to 0.5 points as a tie-breaker. The maximum any song can score is 5.0 points. Songs below 0.5 are filtered out, and the rest are ranked from best match to worst.

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`

  The catalog contains 18 songs. The starter file had 10 songs; 8 more were added to expand genre and mood coverage.

- Did you add or remove any songs

  8 songs were added (IDs 11–18) to cover genres not present in the original dataset: r&b, classical, hip-hop, country, edm, metal, reggae, and blues. No songs were removed.

- What kinds of genres or moods are represented

  Genres: pop, lofi, rock, ambient, synthwave, jazz, indie pop, r&b, classical, hip-hop, country, edm, metal, reggae, blues (15 total). Moods: happy, chill, intense, relaxed, moody, focused, romantic, peaceful, confident, nostalgic, euphoric, angry, uplifting, melancholic (14 total).

- Whose taste does this data mostly reflect

  The data was generated to be structurally diverse rather than to reflect any real listener's taste. The numeric values (energy, valence, tempo, danceability, acousticness) were chosen to match the general characteristics of each genre — for example, classical songs have high acousticness and low energy, while EDM has the inverse. However, since no real listening data was used, the catalog reflects a designer's assumption about what those genres sound like rather than any measured user preference.

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

The system works best when the user has a clear and specific taste profile. A rock listener (genre=rock, mood=intense, energy=0.9) received Storm Runner as their top result with a score of 4.94 out of 5.0 — a near-perfect match that felt correct and was easy to explain. Similarly, a lofi listener received Midnight Coding at the top with a score of 0.965. In both cases the separation between the top result and everything else was large, making the ranking unambiguous.

The biggest strength is transparency. Every recommendation comes with a plain-language explanation of exactly which attributes matched, and the scoring formula is simple enough that a user could manually verify any result. There are no hidden layers, no matrix operations, and no learned parameters — just four clearly documented rules. This makes the system easy to reason about, debug, and explain to someone who has never seen a recommender before.

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

The system ignores any genre or mood not listed as the user's single favorite. A user who enjoys both jazz and hip-hop must pick one, and the other is effectively invisible to the recommender. All users are treated as if they have the same taste shape — one genre, one mood, one energy level — regardless of how complex or contextual their real preferences are.

There is no bias toward high energy by default, but there is a strong bias toward whichever genre the user specifies. Because genre carries 40% of the maximum score, the top results will almost always come from the user's stated genre. Songs from other genres rarely break through even when they match perfectly on every other dimension.

If this system were used in a real product, the most significant fairness risk would be catalog representation. With only 18 songs, any user whose taste falls outside the covered genres receives nothing useful. More subtly, the system cannot serve users whose taste is inherently cross-genre, genre-fluid, or mood-first — which describes a large share of real listeners. A system that works well only for users with narrow, easily labeled preferences will consistently underserve everyone else.

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

Two automated tests in `tests/test_recommender.py` verify the core behavior. The first confirms that a pop/happy user receives the pop/happy song ranked first, checking that the scoring logic sorts correctly. The second confirms that the explanation method returns a non-empty string for any valid song and user pair. Both tests pass.

Beyond the automated tests, three user profiles were run manually against the full 18-song catalog. The rock listener profile consistently returned Storm Runner first (4.94 pts) with clear separation from second place. The lofi listener profile consistently returned Midnight Coding first (0.965 pts) with the rock song scoring below the threshold and disappearing from results entirely. The ambiguous pop/happy profile returned weaker results with scores clustered near the threshold, confirming the expected behavior that a generic profile produces less confident recommendations. These results matched expectations in every case.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

The most impactful near-term improvement would be adding `target_tempo_bpm` and `target_valence` to the `UserProfile`. Tempo is one of the strongest real-world separators between genres — 60 BPM classical and 170 BPM metal are worlds apart — but it is completely ignored in scoring because there is no user preference field to compare against. Valence (emotional positivity) would help distinguish a dark, aggressive high-energy song from a bright, euphoric one, which currently score identically.

Supporting multiple genres or a mood range (rather than a single exact string) would make the system far more useful for real listeners. A profile like `preferred_genres: ["lofi", "jazz"]` or `acceptable_moods: ["chill", "relaxed"]` would prevent the system from filtering out good matches simply because they carry a slightly different label.

Longer term, adding behavioral signals — even simple ones like a list of song IDs the user has played before — would allow the system to avoid re-recommending songs the user already knows, personalize over time, and move toward the hybrid collaborative-plus-content-based approach that real platforms use.

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

The most surprising behavior was how quickly the system became confidently wrong. A rock listener got near-perfect results, which felt impressive — until we noticed the system had simply filtered out everything outside rock entirely. The confidence was not a sign of intelligence; it was a sign of how narrowly the scoring rules had been drawn. A truly good recommendation would sometimes reach outside the stated genre. This system never does.

Building this changed the way real recommender systems look. Spotify's Discover Weekly feels magical precisely because it crosses genre lines in ways this system cannot — surfacing a jazz song for a pop listener because the underlying audio features align, not because both are labeled "pop." That capability requires either collaborative data (other users' behavior) or a much richer feature space than four fields. The labels this system uses — genre, mood — are human-assigned categories. Real platforms work partly with raw audio signals that have no category label at all.

Human judgment still matters at the point where the categories are defined. Someone decided that "chill" and "relaxed" are different moods, or that "indie pop" and "pop" are different genres. Those decisions are embedded in the data and the scoring logic invisibly. A system that appears objective is actually enforcing the categorization choices made long before any user ran a query. Recognizing that the labels themselves carry assumptions is the most important thing this simulation made visible.

