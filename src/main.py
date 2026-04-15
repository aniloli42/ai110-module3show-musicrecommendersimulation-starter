"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs

# ── column widths ────────────────────────────────────────────────
TITLE_W = 28   # max characters for song title before truncation
WIDTH   = 62   # total width of the output box


def _truncate(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"


def _print_header(profile: dict, catalog_size: int) -> None:
    genre   = profile.get("genre", "—")
    mood    = profile.get("mood", "—")
    energy  = profile.get("energy", "—")
    acoustic = "yes" if profile.get("likes_acoustic") else "no"

    print("=" * WIDTH)
    print(f"{'TasteMatch 1.0  —  Music Recommender':^{WIDTH}}")
    print("=" * WIDTH)
    print(f"  Profile  :  genre={genre}  |  mood={mood}  |  energy={energy}  |  acoustic={acoustic}")
    print(f"  Catalog  :  {catalog_size} songs")
    print("-" * WIDTH)


def _print_recommendation(rank: int, song: dict, score: float, explanation: str) -> None:
    title   = _truncate(song["title"], TITLE_W)
    artist  = song["artist"]
    reasons = explanation.split(" · ")

    # Score bar: filled blocks proportional to score out of 5.0
    filled = round((score / 5.0) * 10)
    bar    = "█" * filled + "░" * (10 - filled)

    print(f"\n  #{rank}  {title:<{TITLE_W}}  {score:.2f} / 5.0  [{bar}]")
    print(f"       {artist}")
    for reason in reasons:
        print(f"       • {reason}")


def main() -> None:
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    # ── user profiles ────────────────────────────────────────────
    # Profile A — rock listener (strong genre + mood signal)
    rock_listener = {
        "genre": "rock",
        "mood": "intense",
        "energy": 0.9,
        "likes_acoustic": False,
    }

    # Profile B — lofi listener (low energy, acoustic, chill)
    lofi_listener = {
        "genre": "lofi",
        "mood": "chill",
        "energy": 0.4,
        "likes_acoustic": True,
    }

    # Profile C — pop/happy listener (default verification profile)
    pop_listener = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.7,
        "likes_acoustic": False,
    }

    # ── active profile — swap here to test different listeners ───
    active_profile = pop_listener

    recommendations = recommend_songs(active_profile, songs, k=5)

    _print_header(active_profile, len(songs))

    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        _print_recommendation(rank, song, score, explanation)

    print()
    print("=" * WIDTH)


if __name__ == "__main__":
    main()
