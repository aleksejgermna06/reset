from __future__ import annotations

import logging
from typing import Dict

import numpy as np

logger = logging.getLogger(__name__)


def train_als_and_store(redis_cache, factors: int = 32, iterations: int = 15) -> dict:
    from scipy.sparse import csr_matrix
    from implicit.als import AlternatingLeastSquares

    from app.recommendations.training.data_builder import (
        build_als_matrices,
        build_item_cf_disease_matrix,
    )

    user_to_idx, item_to_idx, conf_matrix = build_als_matrices()
    if not conf_matrix:
        logger.warning("No interactions for ALS training")
        return {"status": "skipped", "users": 0, "items": 0}

    n_users = len(user_to_idx)
    n_items = len(item_to_idx)
    rows, cols, data = [], [], []
    for (u, i), w in conf_matrix.items():
        rows.append(u)
        cols.append(i)
        data.append(w)

    user_item = csr_matrix((data, (rows, cols)), shape=(n_users, n_items))
    model = AlternatingLeastSquares(factors=factors, iterations=iterations, random_state=42)
    model.fit(user_item)

    idx_to_user = {v: k for k, v in user_to_idx.items()}
    idx_to_item = {v: k for k, v in item_to_idx.items()}

    user_factors: Dict[str, list] = {}
    for idx, uid in idx_to_user.items():
        user_factors[str(uid)] = model.user_factors[idx].tolist()

    item_factors: Dict[str, list] = {}
    for idx, iid in idx_to_item.items():
        item_factors[f"plant:{iid}"] = model.item_factors[idx].tolist()

    redis_cache.hset_factors("als:user_factors", user_factors)
    redis_cache.hset_factors("als:item_factors", item_factors)

    d_to_idx, d_matrix = build_item_cf_disease_matrix()
    if d_matrix:
        disease_factors = _simple_svd_factors(d_to_idx, d_matrix, factors=min(factors, 16))
        redis_cache.hset_factors("als:item_factors", {
            **item_factors,
            **{f"disease:{k}": v for k, v in disease_factors.items()},
        })

    redis_cache.set_json("als:model_meta", {
        "algorithm": "implicit_als",
        "factors": factors,
        "users": n_users,
        "items": n_items,
    })

    return {"status": "ok", "users": n_users, "items": n_items}


def _simple_svd_factors(
    entity_to_idx: dict, matrix: dict, factors: int = 16
) -> Dict[str, list]:
    n = len(entity_to_idx)
    if n == 0:
        return {}
    mat = np.zeros((n, n))
    for (i, j), v in matrix.items():
        mat[i, j] = v
    try:
        u, s, _ = np.linalg.svd(mat, full_matrices=False)
        k = min(factors, len(s))
        feats = u[:, :k] * np.sqrt(s[:k])
    except np.linalg.LinAlgError:
        feats = mat

    idx_to_entity = {v: k for k, v in entity_to_idx.items()}
    return {idx_to_entity[i]: feats[i].tolist() for i in range(len(idx_to_entity))}
