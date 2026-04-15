"""
Command line runner for the Music Recommender Simulation.

Runs all defined user profiles — standard and adversarial — and prints
the top-5 recommendations for each one so results can be compared.
"""

from src.recommender import load_songs, recommend_songs

# ── column widths ────────────────────────────────────────────────
TITLE_W = 28
WIDTH   = 62


def _truncate(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"


def _print_header(label: str, profile: dict, catalog_size: int) -> None:
    genre    = profile.get("genre", "—")
    mood     = profile.get("mood", "—")
    energy   = profile.get("energy", "—")
    acoustic = "yes" if profile.get("likes_acoustic") else "no"

    print("\n" + "=" * WIDTH)
    print(f"  {label}")
    print("=" * WIDTH)
    print(f"  genre={genre}  |  mood={mood}  |  energy={energy}  |  acoustic={acoustic}")
    print(f"  Catalog: {catalog_size} songs")
    print("-" * WIDTH)


def _print_recommendation(rank: int, song: dict, score: float, explanation: str) -> None:
    title   = _truncate(song["title"], TITLE_W)
    reasons = explanation.split(" · ")
    filled  = round((score / 5.0) * 10)
    bar     = "█" * filled + "░" * (10 - filled)

    print(f"\n  #{rank}  {title:<{TITLE_W}}  {score:.2f} / 5.0  [{bar}]")
    print(f"       {song['artist']}")
    for reason in reasons:
        print(f"       • {reason}")


def run_profile(label: str, profile: dict, songs: list, k: int = 5) -> None:
    """Runs a single profile and prints its top-k recommendations."""
    results = recommend_songs(profile, songs, k=k)
    _print_header(label, profile, len(songs))
    if not results:
        print("\n  (no songs met the minimum score threshold)")
    for rank, (song, score, explanation) in enumerate(results, start=1):
        _print_recommendation(rank, song, score, explanation)
    print()


def main() -> None:
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    # ════════════════════════════════════════════════════════════
    # STANDARD PROFILES
    # ════════════════════════════════════════════════════════════

    # Profile 1 — High-Energy Pop
    # Strong genre + mood match; tests the happy/energetic pop listener
    high_energy_pop = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.9,
        "likes_acoustic": False,
    }

    # Profile 2 — Chill Lofi
    # Low energy, acoustic, chill — tests the study/focus listener
    chill_lofi = {
        "genre": "lofi",
        "mood": "chill",
        "energy": 0.35,
        "likes_acoustic": True,
    }

    # Profile 3 — Deep Intense Rock
    # Maximum energy + aggressive mood — tests the gym/workout listener
    deep_intense_rock = {
        "genre": "rock",
        "mood": "intense",
        "energy": 0.95,
        "likes_acoustic": False,
    }

    # ════════════════════════════════════════════════════════════
    # ADVERSARIAL / EDGE CASE PROFILES
    # Designed to expose unexpected or borderline behaviour
    # ════════════════════════════════════════════════════════════

    # Edge 1 — Conflicting Energy + Mood
    # energy=0.9 says "give me something intense" but mood="peaceful"
    # says "give me something calm". These two signals directly contradict.
    # Expected: peaceful songs score high on mood but low on energy,
    # high-energy songs score high on energy but miss mood — no song wins cleanly.
    conflicting_energy_mood = {
        "genre": "classical",
        "mood": "peaceful",
        "energy": 0.9,
        "likes_acoustic": True,
    }

    # Edge 2 — Genre Not in Catalog
    # "jazz-fusion" does not exist in songs.csv. Genre points will always
    # be 0. The system must fall back to mood + energy alone.
    # Expected: weak results; only songs whose mood and energy are close survive.
    unknown_genre = {
        "genre": "jazz-fusion",
        "mood": "focused",
        "energy": 0.5,
        "likes_acoustic": False,
    }

    # Edge 3 — Extreme Low Energy
    # energy=0.0 is the absolute minimum. Only the slowest, quietest songs
    # should score well on energy. Most catalog songs have energy > 0.3,
    # so the energy term will penalise nearly everything.
    extreme_low_energy = {
        "genre": "ambient",
        "mood": "relaxed",
        "energy": 0.0,
        "likes_acoustic": True,
    }

    # Edge 4 — Acoustic + Angry (unusual combo)
    # Acoustic preference usually pairs with calm genres, but this user
    # wants angry mood at high energy with acoustic sound.
    # Country (nostalgic, acoustic) and blues (melancholic, acoustic) exist
    # but neither matches "angry" mood — tests cross-attribute tension.
    acoustic_angry = {
        "genre": "blues",
        "mood": "angry",
        "energy": 0.85,
        "likes_acoustic": True,
    }

    # ════════════════════════════════════════════════════════════
    # RUN ALL PROFILES
    # ════════════════════════════════════════════════════════════

    profiles = [
        ("Standard 1 — High-Energy Pop",        high_energy_pop),
        ("Standard 2 — Chill Lofi",              chill_lofi),
        ("Standard 3 — Deep Intense Rock",       deep_intense_rock),
        ("Edge 1 — Conflicting Energy + Mood",   conflicting_energy_mood),
        ("Edge 2 — Unknown Genre (jazz-fusion)", unknown_genre),
        ("Edge 3 — Extreme Low Energy (0.0)",    extreme_low_energy),
        ("Edge 4 — Acoustic + Angry",            acoustic_angry),
    ]

    for label, profile in profiles:
        run_profile(label, profile, songs, k=5)


if __name__ == "__main__":
    main()
