# Reflection: Profile Comparisons

This file compares pairs of user profiles that were tested against the recommender.
The goal is to explain, in plain language, what changed between profiles and why
the results make sense — or don't.

---

## Pair 1: High-Energy Pop vs Chill Lofi

**Pop profile:** genre=pop, mood=happy, energy=0.9, acoustic=no
**Lofi profile:** genre=lofi, mood=chill, energy=0.35, acoustic=yes

The two profiles point in completely opposite directions and the results reflect that.
The pop listener got Sunrise City first — a bright, fast pop song with happy lyrics.
The lofi listener got Library Rain first — a quiet, slow background track made for
studying or winding down. The same catalog produced two completely different top-5
lists because genre and mood together are worth more than half the total score.

What is interesting is that almost no songs appeared in both lists. The pop list
favored high-energy, electronic songs. The lofi list favored low-energy, acoustic songs.
This makes sense — the scoring system treats them as two separate taste profiles with
almost nothing in common, which is probably accurate. A person in the mood for upbeat
pop and a person looking for something calm to play while reading really are looking
for different things.

The one thing both profiles had in common: energy proximity contributed the most
points to every song that ranked below first place. Once the genre-matched songs were
placed at the top, energy became the tiebreaker for everything else.

---

## Pair 2: High-Energy Pop vs Deep Intense Rock

**Pop profile:** genre=pop, mood=happy, energy=0.9, acoustic=no
**Rock profile:** genre=rock, mood=intense, energy=0.95, acoustic=no

Both profiles want high energy and both dislike acoustic sound, so they are more
similar to each other than either is to the lofi profile. Despite that, their top
results were different songs from completely different genres.

The pop listener got Sunrise City. The rock listener got Storm Runner. Each is the
only song in the catalog that matches both genre and mood for its respective profile,
so there was never any competition for first place.

Where it gets interesting is positions two and three. The pop listener's list included
Gym Hero — a pop song tagged as "intense" rather than "happy." This confused the
results. Gym Hero is pop, so it earned genre points. Its energy is 0.93, which is very
close to the user's target of 0.9, so it earned nearly full energy points. But the user
asked for "happy" and Gym Hero is "intense." The system didn't disqualify it — a mood
mismatch just gives zero points, not a negative score. So Gym Hero still ranked third,
carried by its pop genre label and strong energy match, even though the mood was wrong.

For a non-programmer: imagine asking a librarian for "fun, light-hearted books" and
getting a war novel because it's in the same genre as something you liked before and
happens to be the right length. The librarian gave it points for category and length
but forgot to penalise it for being completely the wrong tone.

The rock listener's second-place result was also Gym Hero — this time for its intense
mood (which matched the rock listener's mood) and its near-perfect energy match.
So Gym Hero is one of those songs that "leaks" into multiple profiles because it is
energetic and partially matches different things for different users.

---

## Pair 3: Deep Intense Rock vs Acoustic + Angry (Edge Case)

**Rock profile:** genre=rock, mood=intense, energy=0.95, acoustic=no
**Acoustic + Angry profile:** genre=blues, mood=angry, energy=0.85, acoustic=yes

These two profiles both want loud, aggressive music. But one specifies rock and
dislikes acoustic instruments, while the other specifies blues and prefers acoustic
ones. The catalog responded very differently.

The rock listener got Storm Runner cleanly at number one — it is the only rock song
and it matched genre, mood, and energy all at once.

The acoustic + angry listener's results were more conflicted. Shattered Glass (metal,
angry, high-energy) ranked first because its mood and energy matched well. But the
user also said they prefer acoustic sound, and Shattered Glass has an acousticness
of only 0.06 — almost entirely electronic. It ranked first despite being almost the
opposite of what the user asked for in terms of sound texture.

Rainy Window (blues, melancholic) ranked second — it matched the genre (blues) and
is genuinely acoustic (acousticness=0.74), but its energy is only 0.33, far from the
user's target of 0.85, and its mood is "melancholic" rather than "angry."

So neither result was fully satisfying. Shattered Glass got the energy right but
missed acoustic and mood. Rainy Window got the genre and acoustic right but missed
energy and mood. The profile had internally conflicting requirements — blues music
in the catalog tends to be slow and acoustic, but the user also wanted high energy
and anger — and the catalog had no song that delivered all four at once.

This is a real pattern in recommender systems: a user whose preferences don't align
with how songs are clustered in the catalog will always get a compromise result, not
a perfect one.

---

## Pair 4: Chill Lofi vs Extreme Low Energy (Edge Case)

**Lofi profile:** genre=lofi, mood=chill, energy=0.35, acoustic=yes
**Extreme low energy profile:** genre=ambient, mood=relaxed, energy=0.0, acoustic=yes

Both profiles want something quiet and acoustic. The lofi listener got excellent
results — Library Rain and Midnight Coding both matched genre, mood, and energy
closely. The extreme low energy listener got much weaker results.

The reason is that no song in the catalog has energy near 0.0. The quietest song is
Still Waters at 0.15, followed by Spacewalk Thoughts at 0.28. Asking for energy=0.0
is asking for something so calm it barely exists in the catalog. Every single song
scored poorly on energy for this profile, which made the rankings feel arbitrary —
Spacewalk Thoughts ranked first mainly because it matched the "ambient" genre, not
because it was a great energy match.

This illustrates the catalog energy gap problem. The lofi listener was lucky: lofi
songs in the catalog cluster around energy 0.35–0.42, which is very close to what
they asked for. The ambient listener asked for something quieter than anything in
the catalog, so every result was a compromise.

The difference between these two profiles is not really about preferences — it is
about whether the catalog has songs that live in the same energy neighborhood as
what the user wants. This is a data problem, not a scoring problem.

---

## Pair 5: Unknown Genre (Edge Case) vs Any Standard Profile

**Unknown genre profile:** genre=jazz-fusion, mood=focused, energy=0.5, acoustic=no
**Compared against any standard profile**

The clearest contrast in the entire test set is between a profile with a recognizable
genre and one with a genre the catalog doesn't have.

For every standard profile, the top result scored above 4.5 out of 5.0 — a confident,
decisive recommendation. For the unknown genre profile, the top result was Focus Flow
at 2.51 — barely more than halfway. The rest of the list scored below 1.3.

When the genre doesn't match anything in the catalog, the system loses its strongest
signal and has to fall back on mood and energy alone. Focus Flow ranked first because
it matched the "focused" mood and had energy reasonably close to 0.5. But there was
no conviction in the result — it was the least-bad option, not a good match.

This is what happens to real users who have niche tastes that a platform hasn't
catalogued yet. The system keeps working, but the recommendations feel generic and
unconvincing. The scores tell the honest story: a 2.51 out of 5.0 is the system
saying "I found something, but I'm not very confident about it."
