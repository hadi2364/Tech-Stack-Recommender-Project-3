"""
engine.py — Core recommendation logic using TF-IDF + cosine similarity.
"""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def load_dataset(path: str) -> pd.DataFrame:
    """
    Load the roles/skills CSV from disk.

    Args:
        path: Absolute or relative path to the CSV file.

    Returns:
        DataFrame with columns ['role', 'skills'].

    Raises:
        FileNotFoundError: If the CSV does not exist at the given path.
    """
    df = pd.read_csv(path)
    df["skills"] = df["skills"].str.strip()
    return df


def recommend(
    user_skills: list[str],
    df: pd.DataFrame,
    top_n: int = 3,
) -> tuple[pd.DataFrame, bool]:
    """
    Recommend the top-N career roles that best match the user's skills.

    Uses a shared TF-IDF vocabulary built from both the dataset and the user's
    input, then ranks roles by cosine similarity to the user vector.

    Args:
        user_skills: List of skill strings provided by the user.
        df:          DataFrame returned by ``load_dataset``.
        top_n:       Number of top results to return (default 3).

    Returns:
        A tuple of:
          - DataFrame with columns ['role', 'skills', 'match_percent'],
            sorted by descending match_percent.
          - cold_start (bool): True when all similarity scores are 0 and the
            fallback "popular roles" ranking was used instead.

    Raises:
        ValueError: If fewer than 3 skills are supplied.
    """
    if len(user_skills) < 3:
        raise ValueError(
            "Please provide at least 3 skills so I can make a meaningful recommendation. "
            f"You gave {len(user_skills)}."
        )

    user_text = " ".join(user_skills)
    corpus = df["skills"].tolist() + [user_text]

    vectorizer = TfidfVectorizer(token_pattern=r"[^\s]+")
    tfidf_matrix = vectorizer.fit_transform(corpus)

    # Last row is the user vector; all others are role vectors
    role_vectors = tfidf_matrix[:-1]
    user_vector = tfidf_matrix[-1]

    scores = cosine_similarity(user_vector, role_vectors).flatten()

    cold_start = bool((scores == 0).all())

    result = df.copy()
    result["match_percent"] = scores * 100

    if cold_start:
        # Fallback: rank by number of listed skills as a "popularity" proxy
        result["match_percent"] = result["skills"].str.split().apply(len).astype(float)
        result = result.sort_values("match_percent", ascending=False).head(top_n)
        result["match_percent"] = 0.0
    else:
        result = result.sort_values("match_percent", ascending=False).head(top_n)
        result["match_percent"] = result["match_percent"].round(1)

    return result.reset_index(drop=True), cold_start
