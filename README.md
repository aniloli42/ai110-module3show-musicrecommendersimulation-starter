# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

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

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

