def rank_candidates(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: (-x["score"], x.get("candidate_name", "").lower()))
