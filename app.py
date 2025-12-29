"""Documentation of script app.py.

This module implements an app to test a LRU cache implementation.

Usage
-----
    - pyhton3 app.py -m # -r #,#,...,#

    Where:  -m is the size of the cache;
            -r is the list of requests.

    The size of the cache must be an int; the list of requests is a
    comma-separetad sequence of keys that may or may not exist in the database.

Functions
---------
    - main()
"""

from __future__ import annotations 

from os.path import basename
from logging import DEBUG, Logger, basicConfig, getLogger
from typing import Any

from lru_cache import LRUCache
from utils import Input, get_input, load_database


logger: Logger = getLogger(basename(__file__))
basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=DEBUG)


def main() -> None:
    """Run the script in full."""
    input: Input | None = get_input()
    if input is not None:
        database: dict = load_database()
        lru_cache = LRUCache(input.max_cache_size)
        for key in input.requests:
            if key not in database.keys():
                logger.info(f"Invalid request key: {key}.")
                value: Any = None
            else:
                value: Any = lru_cache.get(key)
                if value is None:
                    value = database[key]
                    lru_cache.set(key, value)
            logger.info(f"Returning {value}.")
        logger.info(f"Current cache: {lru_cache.get_descriptor()}")
        logger.info(
            f"Current usage state: {lru_cache.get_state()}."
        )


if __name__ == '__main__':
    main()