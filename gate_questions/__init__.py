"""Unified GATE 2027 Question Bank Aggregator and Schema Validator."""

import logging
from typing import Any

from gate_validator import validate_bank

from .algorithms import QUESTIONS as ALGO_Q
from .coa import QUESTIONS as COA_Q
from .compiler_design import QUESTIONS as CD_Q
from .computer_networks import QUESTIONS as CN_Q
from .databases import QUESTIONS as DB_Q
from .digital_logic import QUESTIONS as DL_Q
from .discrete_math import QUESTIONS as DM_Q
from .engineering_math import QUESTIONS as EM_Q
from .general_aptitude import QUESTIONS as GA_Q
from .operating_systems import QUESTIONS as OS_Q
from .programming_ds import QUESTIONS as PDS_Q
from .pyqs import PYQS as PYQ_LIST
from .toc import QUESTIONS as TOC_Q

logger = logging.getLogger(__name__)

_RAW_LISTS = [
    DM_Q,
    EM_Q,
    DL_Q,
    COA_Q,
    PDS_Q,
    ALGO_Q,
    TOC_Q,
    CD_Q,
    OS_Q,
    DB_Q,
    CN_Q,
    GA_Q,
    PYQ_LIST,
]


def _load_and_validate() -> list[dict[str, Any]]:
    merged: list[dict[str, Any]] = []
    for sublist in _RAW_LISTS:
        merged.extend(sublist)

    errors = validate_bank(merged)
    if errors:
        raise ValueError("GATE question bank validation failed:\n" + "\n".join(errors))

    return merged


ALL_GATE_QUESTIONS: list[dict[str, Any]] = _load_and_validate()

__all__ = ["ALL_GATE_QUESTIONS"]
