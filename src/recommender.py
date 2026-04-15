import csv
from typing import List, Dict, Tuple
from dataclasses import dataclass, asdict


@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float


@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


# ---------------------------------------------------------------------------
# Scoring recipe (max 5.0 points)
#
#   +1.0  genre exact match          (was 2.0 — halved in weight-shift experiment)
#   +1.5  mood exact match           (context signal — 14 moods in catalog)
#   +2.0  energy proximity           (continuous: (1 - |diff|) × 2.0 — doubled)
#   +0.5  acoustic preference        (acousticness × 0.5  or  (1-acousticness) × 0.5)
#
# Minimum threshold to appear in results: 0.5 points
# ---------------------------------------------------------------------------

MIN_SCORE = 0.5
MAX_SCORE = 5.0


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against a user preference dictionary.

    Algorithm recipe:
      +1.0  genre exact match
      +1.5  mood exact match
      +2.0  energy proximity  — linear: (1 - |song.energy - user.energy|) × 2.0
      +0.5  acoustic pref     — acousticness × 0.5  or  (1 - acousticness) × 0.5

    Returns:
        (score, reasons)
        score   — float in range 0.0 – 5.0
        reasons — list of strings describing each point contribution,
                  e.g. ["genre match (+1.0)", "energy proximity (+0.87)"]
    """
    genre          = user_prefs.get("genre", "")
    mood           = user_prefs.get("mood", "")
    user_energy    = float(user_prefs.get("energy", 0.5))
    likes_acoustic = bool(user_prefs.get("likes_acoustic", False))

    points:  float      = 0.0
    reasons: List[str]  = []

    # Rule 1 — Genre exact match (+1.0)
    if song["genre"] == genre:
        points += 1.0
        reasons.append("genre match (+1.0)")

    # Rule 2 — Mood exact match (+1.5)
    if song["mood"] == mood:
        points += 1.5
        reasons.append("mood match (+1.5)")

    # Rule 3 — Energy proximity, linear distance (up to +2.0)
    energy_pts = round((1.0 - abs(song["energy"] - user_energy)) * 2.0, 2)
    points += energy_pts
    reasons.append(f"energy proximity (+{energy_pts})")

    # Rule 4 — Acoustic preference (up to +0.5)
    if likes_acoustic:
        acoustic_pts = round(song["acousticness"] * 0.5, 2)
    else:
        acoustic_pts = round((1.0 - song["acousticness"]) * 0.5, 2)
    points += acoustic_pts
    reasons.append(f"acoustic match (+{acoustic_pts})")

    return round(points, 4), reasons


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """

    def __init__(self, songs: List[Song]):
        """Initialises the recommender with a list of Song objects to score against."""
        self.songs = songs

    def _song_to_prefs(self, user: UserProfile) -> Dict:
        """Converts a UserProfile dataclass to the dict format score_song expects."""
        return {
            "genre":          user.favorite_genre,
            "mood":           user.favorite_mood,
            "energy":         user.target_energy,
            "likes_acoustic": user.likes_acoustic,
        }

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Returns the top-k Song objects ranked by score for the given UserProfile."""
        user_prefs = self._song_to_prefs(user)

        # Score every song using the shared score_song function
        scored = []
        for song in self.songs:
            song_dict = asdict(song)
            pts, _ = score_song(user_prefs, song_dict)
            scored.append((song, pts))

        # Drop songs below the minimum threshold
        scored = [(song, pts) for song, pts in scored if pts >= MIN_SCORE]

        # Sort: highest points first; tie-break by energy closeness
        scored.sort(
            key=lambda x: (-x[1], abs(x[0].energy - user.target_energy))
        )

        # Artist diversity: prefer one song per artist; fill remaining slots if needed
        seen_artists: set = set()
        diverse: List[Song] = []
        for song, _ in scored:
            if song.artist not in seen_artists:
                diverse.append(song)
                seen_artists.add(song.artist)
            if len(diverse) == k:
                break

        if len(diverse) < k:
            included_ids = {song.id for song in diverse}
            for song, _ in scored:
                if song.id not in included_ids:
                    diverse.append(song)
                if len(diverse) == k:
                    break

        return diverse

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Returns a human-readable string listing why a song matches the user profile."""
        user_prefs = self._song_to_prefs(user)
        _, reasons = score_song(user_prefs, asdict(song))
        return " · ".join(reasons)


def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            songs.append({
                "id":           int(row["id"]),
                "title":        row["title"],
                "artist":       row["artist"],
                "genre":        row["genre"],
                "mood":         row["mood"],
                "energy":       float(row["energy"]),
                "tempo_bpm":    float(row["tempo_bpm"]),
                "valence":      float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
            })
    return songs


def recommend_songs(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py

    Pipeline:
      1. Judge  — score every song with score_song() using a list comprehension
      2. Filter — drop songs below MIN_SCORE
      3. Rank   — sort by score desc; tie-break by energy closeness
      4. Diversity — one song per artist (fill slots if catalog is small)
      5. Return — top-k as (song, score, explanation) tuples

    sorted() vs .sort()
    -------------------
    .sort() mutates the list IN PLACE and returns None.
        scored.sort(key=...)      # scored is now reordered; original order is gone
        result = scored.sort(...) # result is None — a common bug

    sorted() returns a NEW sorted list and leaves the original unchanged.
        ranked = sorted(scored, key=...)  # scored is untouched; ranked is a new list

    We use sorted() here because we may still need the unranked `scored` list
    in the diversity fallback step. Keeping the original intact avoids subtle
    bugs when the same data is used more than once in the pipeline.
    """
    user_energy = float(user_prefs.get("energy", 0.5))

    # Step 1 — Judge: score every song in one list comprehension.
    # score_song() is called exactly once per song; we unpack both return values.
    scored: List[Tuple[Dict, float, List[str]]] = [
        (song, pts, reasons)
        for song in songs
        for pts, reasons in [score_song(user_prefs, song)]
    ]

    # Step 2 — Filter: discard songs that match nothing meaningful
    scored = [(song, pts, reasons) for song, pts, reasons in scored if pts >= MIN_SCORE]

    # Step 3 — Rank: sorted() returns a new list; original `scored` stays intact
    # Primary key: score descending (-pts). Tie-break: energy closeness ascending.
    ranked = sorted(
        scored,
        key=lambda x: (-x[1], abs(x[0]["energy"] - user_energy))
    )

    # Step 4 — Diversity: prefer one song per artist; fill remaining slots if needed
    seen_artists: set = set()
    diverse: List[Tuple[Dict, float, List[str]]] = []

    for song, pts, reasons in ranked:
        if song["artist"] not in seen_artists:
            diverse.append((song, pts, reasons))
            seen_artists.add(song["artist"])
        if len(diverse) == k:
            break

    if len(diverse) < k:
        included_ids = {s["id"] for s, _, _ in diverse}
        for song, pts, reasons in ranked:
            if song["id"] not in included_ids:
                diverse.append((song, pts, reasons))
            if len(diverse) == k:
                break

    # Step 5 — Return top-k as (song, score, explanation) tuples
    return [
        (song, pts, " · ".join(reasons))
        for song, pts, reasons in diverse
    ]
