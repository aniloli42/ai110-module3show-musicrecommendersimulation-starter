# 🎧 Model Card: Music Recommender Simulation

---

## 1. Model Name

**TasteMatch 1.0**

A content-based music recommender that matches songs to a user's stated taste profile and explains every result in plain language.

---

## 2. Goal / Task

The goal is to suggest songs a user will probably enjoy based on four things they tell us: their favorite genre, their favorite mood, how energetic they want the music to feel, and whether they prefer acoustic or electronic sound.

The system does not predict what a user will like from behavior. It does not learn from play history, skips, or likes. It only scores songs against preferences the user gives it directly.

---

## 3. Data Used

- **Catalog size:** 18 songs in `data/songs.csv`
- **Features per song:** genre, mood, energy (0.0–1.0), tempo in BPM, valence, danceability, acousticness
- **Features used in scoring:** genre, mood, energy, acousticness — the other four are stored but not scored
- **Genres covered:** pop, lofi, rock, ambient, synthwave, jazz, indie pop, r&b, classical, hip-hop, country, edm, metal, reggae, blues (15 total)
- **Moods covered:** happy, chill, intense, relaxed, moody, focused, romantic, peaceful, confident, nostalgic, euphoric, angry, uplifting, melancholic (14 total)
- **Limits:** 13 of 15 genres have only one song. 11 of 14 moods have only one song. The data skews toward Western English-language music and has no representation of Latin, African, South Asian, or East Asian genres. Energy values have a gap between 0.54 and 0.75 — no song exists in that range.

---

## 4. Algorithm Summary

Every song gets a score from 0 to 5. Higher score means better match. Here is how points are awarded:

- **Genre match: up to +1.0** — if the song's genre exactly matches what the user asked for, it gets a full point. If not, it gets nothing for this step.
- **Mood match: +1.5** — same idea. Exact match gets 1.5 points. Any other mood gets zero.
- **Energy closeness: up to +2.0** — this is a sliding scale. A song whose energy is almost identical to what the user wants gets close to 2 points. A song that is very far away gets close to zero. The formula is: `(1 minus the gap between the song's energy and the user's target) times 2`.
- **Acoustic preference: up to +0.5** — if the user likes acoustic music, songs with high acousticness get a bonus. If they prefer electronic, songs with low acousticness get a bonus. This acts as a small tiebreaker.

After scoring, songs below 0.5 are removed. The rest are sorted highest to lowest. A rule prevents the same artist from appearing twice in a row. The top five are returned with a short explanation of why each made the list.

---

## 5. Observed Behavior / Biases

**Genre lock-in.** Most genres only have one song. A user who asks for country will always get Dirt Roads at number one, no matter what. There is no variety inside a genre.

**Energy gap.** No song in the catalog has energy between 0.54 and 0.75. A user who wants medium energy (around 0.6) will never get a song that closely matches their target. They are quietly disadvantaged by missing data, not bad logic.

**Mood dead zones.** If a user wants "nostalgic" or "euphoric" or "uplifting," there is only one song for each of those moods. If that one song does not match their genre either, they lose all categorical points and get generic results driven only by energy.

**Mood misses are invisible.** The system gives zero points for a mood mismatch, but it does not penalize it. This means a song with the wrong mood but the right genre and energy can still rank in the top five. Gym Hero (pop, intense) consistently shows up for users who asked for "happy pop" because its genre and energy are strong — even though its mood is wrong. A mood mismatch should cost something, not just fail to earn points.

**Categorical signals can override numeric reality.** Genre and mood together are worth 2.5 out of 5 maximum points. A song that perfectly matches both will usually rank first even if its energy is a terrible match. In one test, a calm classical song with energy 0.15 ranked first for a user who asked for energy 0.9 because it matched genre and mood before energy was even considered.

---

## 6. Evaluation Process

Seven profiles were tested against the 18-song catalog.

**Standard profiles (3):**
- High-Energy Pop (genre=pop, mood=happy, energy=0.9)
- Chill Lofi (genre=lofi, mood=chill, energy=0.35)
- Deep Intense Rock (genre=rock, mood=intense, energy=0.95)

**Adversarial profiles (4) — designed to find weaknesses:**
- Classical/Peaceful at energy=0.9 (conflicting preferences)
- jazz-fusion genre (not in catalog)
- Ambient/Relaxed at energy=0.0 (extreme low energy)
- Blues/Angry at energy=0.85, acoustic=yes (unusual combo)

The standard profiles all produced the expected top result with a high score. The adversarial profiles revealed the biases listed above.

A weight-shift experiment was also run: genre weight was halved (2.0 → 1.0) and energy was doubled (1.0 → 2.0). This kept the maximum score at 5.0. The standard profiles did not change their top results. The Acoustic + Angry profile improved — the metal song correctly moved to first place over the blues song. The conflicting profile improved slightly but still had the wrong song at the top.

What surprised us most: Gym Hero kept appearing in the top five for "happy pop" users even though it is tagged as "intense." It earned this through genre and energy alone, without ever matching mood. The system did not push it down because a mood miss is worth 0, not negative.

---

## 7. Intended Use and Non-Intended Use

**This system IS designed for:**
- Learning how content-based filtering works
- Classroom or study exploration of recommendation logic
- Testing how different scoring weights change results
- Practicing Python with real data

**This system is NOT designed for:**
- Real music apps or real users
- Replacing Spotify, YouTube Music, or any actual platform
- Users with complex or cross-genre taste
- Any situation where fairness across listener types matters
- Catalogs larger than a few dozen songs without performance improvements

---

## 8. Ideas for Improvement

**Add tempo as a scoring feature.** Right now tempo is stored for every song but never used. A user who wants calm, slow music and a user who wants fast, driving music would both get the same score for a song at 110 BPM. Adding a target tempo to the user profile would make energy and tempo work together to give a more accurate picture of what "high energy" actually means to a specific person.

**Let mood mismatches cost points.** Right now a wrong mood earns 0. It should cost a small penalty — maybe −0.5. This would stop songs like Gym Hero from ranking highly for "happy pop" users just because their genre and energy are strong.

**Support mood groups instead of exact strings.** "Relaxed" and "chill" are different labels for similar feelings. The system treats them as completely unrelated. Grouping similar moods together (or using a similarity score between moods) would reduce the dead zone problem where a user gets nothing from mood matching just because the label is slightly different.

---

## 9. Personal Reflection

**Biggest learning moment:**
The most important thing I learned was that bias in a recommender often lives in the data, not the code. The energy gap between 0.54 and 0.75 was not a bug in the algorithm — it was a gap in the catalog that quietly made the system unfair to certain users. I would not have found it by reading the code. It only became visible when I ran a targeted analysis on the data itself.

**How AI tools helped — and when I had to check them:**
AI tools were useful for generating the scoring logic structure, suggesting adversarial profiles I might not have thought of, and drafting plain-language explanations. I had to verify the math manually every time a weight was changed — the tools would sometimes describe the formula correctly in prose but apply it incorrectly in code, especially around the edge cases where the energy score could exceed its intended maximum if the formula was slightly off.

**What surprised me about how a simple algorithm can still "feel" like recommendations:**
The most surprising thing was how quickly simple point-based scoring produced results that felt meaningful. When a user profile matched a song on all four dimensions, the output genuinely felt like a recommendation — it was the right song and you could see exactly why. The algorithm did not learn anything; it just did arithmetic. But arithmetic on the right features, with the right weights, produced something that resembled intelligence. It made me realize that a lot of what feels like "AI" in real products is careful feature selection and weight calibration, not deep learning.

**What I would try next:**
If I extended this project, I would add a simple feedback loop. After showing the top five results, the user could mark each one as "yes" or "skip." The system would adjust weights slightly based on that feedback — lowering genre weight if the user keeps skipping genre-matched songs, raising energy weight if they keep picking songs with closer energy values. This would not require machine learning. It would just be arithmetic that updates itself from one session to the next, which is how the earliest real recommenders worked before neural networks became standard.
