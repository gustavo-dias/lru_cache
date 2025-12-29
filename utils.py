"""Documentation of module utils.py.

This module provides resources to implement an app useful to test a LRU cache.

Classes
-------
    - Input(BaseModel)

Functions
---------
    - load_database() -> dict
    - convert_to_int(value: Any) -> int | Any
    - get_input() -> Input | None
"""

from argparse import ArgumentParser
from os.path import basename, join, dirname
from logging import DEBUG, Logger, basicConfig, getLogger
from pathlib import Path
from typing import Any

from polars import read_csv
from pydantic import BaseModel


logger: Logger = getLogger(basename(__file__))
basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=DEBUG)

_DB_FILENAME: str = "database.csv"

class Input(BaseModel):
    """"""

    max_cache_size: int
    requests: list

def load_database() -> dict:
    """Load the database as a dictionary"""
    return dict(
        read_csv(Path(join(dirname(__file__), _DB_FILENAME))).iter_rows()
    )

def convert_to_int(value: Any) -> int | Any:
    """Convert value to int.
    
    If not convertible, return value as is.
    """
    try:
        return int(value)
    except Exception:
        return value

def list_of_requests(argument: str) -> list:
    """"""
    return [convert_to_int(request) for request in argument.split(',')]

def get_input() -> Input | None:
    """"""
    parser = ArgumentParser(
        prog='LRU cache test app',
        description='Simulate the usage of a LRU cache.',
    )
    parser.add_argument(
        '-m',
        '--max_cache_size',
        type=int,
        required=True,
    )
    parser.add_argument(
        '-r',
        '--requests',
        type=list_of_requests,
        required=True,
    )
    try:
        args = parser.parse_args()
    except SystemExit:
        logger.error("Check docs for usage examples.")
        return None
    else:
        return Input(
            max_cache_size=args.max_cache_size,
            requests=args.requests,
        )


if __name__ == '__main__':
    pass