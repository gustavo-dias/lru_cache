"""Documentation of module lru_cache.py.

This module provides two classes to implement a LRU singleton cache. The 
cache's usage state is implemented as a linked list.

Classes
-------
    - ElementLinkedList
    - LRUCache
"""

from __future__ import annotations

from os.path import basename
from logging import DEBUG, Logger, basicConfig, getLogger
from typing import Any


logger: Logger = getLogger(basename(__file__))
basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=DEBUG)


class LRUCache(object):
    """Class that implements a LRU cache.
    
    It implements the singleton pattern.
    """

    _instance: LRUCache | None = None

    def __new__(cls, *args, **kwargs) -> LRUCache:
        """Instantiate a new LRUCache object.
        
        If an instance already exists, return it (singleton pattern).
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, max_cache_size: int) -> None:
        """Initialize a LRUCache object."""
        self.max_cache_size: int = max_cache_size
        self._cache: dict = {}
        self._ll_root: ElementLinkedList = ElementLinkedList(value="ll_root")
        self._mru_element: ElementLinkedList = self._ll_root # most recently
        self._lru_element: ElementLinkedList = self._ll_root # least recently

    def get_descriptor(self) -> str:
        """Get the cache descriptor.
        
        Returns a string with the cache's elements.
        """
        if len(self._cache) == 0:
            return "Empty cache."
        else:
            return "{" + ", ".join(
                    f"'{key}': '{str(value)}'"
                    for key, value in self._cache.items()
                ) + "}"

    def get_state(self) -> str:
        """Get the cache state.
        
        Returns a string with a chain from the MRU down to the LRU element.
        """
        if len(self._cache) == 0:
            return "Empty cache."
        else:
            state: str = "(MRU) "
            element = self._mru_element
            for _ in self._cache.items():
                state = state + f"{self._get_key_of(element)} -> "
                element = element.previous
            return "(LRU)".join(state.rsplit("-> ", 1))

    def _insert_in_linked_list(self, element: ElementLinkedList) -> None:
        """"""
        if self._mru_element == self._ll_root:
            self._mru_element = element
            self._mru_element.previous = self._ll_root
        elif self._mru_element.previous == self._ll_root:
            self._lru_element = self._mru_element
            self._mru_element = element
            self._lru_element.next = self._mru_element
            self._mru_element.previous = self._lru_element
        else:
            self._mru_element.next = element
            element.previous = self._mru_element
            self._mru_element = element

    def set(self, key: Any, value: Any) -> None:
        """Insert the pair (key, value) into the cache.
        
        If key is already in the cache, it does nothing; othewise, it inserts
        the tuple in the cache, in the linked list and it checks cache state.
        """
        if key in self._cache.keys():
            logger.warning(f"Key {key} already in cache. Nothing to do.")
        else:
            logger.info(f"Adding {(key, value)} to cache...")
            new_element = ElementLinkedList(value)
            self._insert_in_linked_list(new_element)
            self._cache[key] = new_element
            self._check_cache_state()

    def _get_key_of(self, cached_element: ElementLinkedList) -> Any:
        """Get the key of an element in the cache.
        
        Raises
        ------
            - IndexError if cached_element is not in the cache.
        """
        return [
            key for key, element in self._cache.items() 
            if element == cached_element.value
        ][0]

    def _check_cache_state(self) -> None:
        """Check cache state.
        
        If len(self._cache) > self.max_cache_size, it pops the LRU from the
        cache.
        """
        if len(self._cache) > self.max_cache_size:
            logger.info(
                    f"Max cache limit ({self.max_cache_size}) reached, "
                    "dropping LRU..."
                )
            self._cache.pop(self._get_key_of(self._lru_element))

    def _update_as_MRU(self, element: ElementLinkedList) -> None:
        """"""
        # we point element's next to self to break the link with the previous
        # next element; pylance does not accept setting it to None.
        element.next = element
        element.previous = self._mru_element
        self._mru_element.next = element
        self._mru_element = element

    def _update_as_LRU(self, element: ElementLinkedList) -> None:
        """"""
        self._lru_element = element
        self._lru_element.previous = self._ll_root

    def _update_linked_list(self, element: ElementLinkedList) -> None:
        """"""
        if element == self._lru_element:
            self._update_as_LRU(element.next)
            self._update_as_MRU(element)
        elif element != self._mru_element:
            element.previous.next = element.next
            element.next.previous = element.previous
            self._update_as_MRU(element)
        else:
            # nothing to do when (element == self._mru_element) is true
            pass

    def get(self, key: Any) -> Any | None:
        """Get the value of key.

        Returns None if key is not in cache.
        """
        logger.info(f"Getting key {key}...")
        if key in self._cache.keys():
            element: ElementLinkedList = self._cache[key]
            self._update_linked_list(element)
            return element.value
        else:
            logger.info(f"Key {key} not in cache.")
            return None

class ElementLinkedList(object):
    """Class that represents an element of a linked list.
    
    It initializes the attributes previous and next to self.
    """

    def __init__(self, value: Any) -> None:
        """Initialize an ElementLinkedList object."""
        self.value = value
        # TODO:is there a better way to initialize instead of pointing to self?
        self._previous: ElementLinkedList = self
        self._next: ElementLinkedList = self

    @property
    def previous(self) -> ElementLinkedList:
        """"""
        return self._previous

    @previous.setter
    def previous(self, value: ElementLinkedList) -> None:
        """"""
        if not isinstance(value, ElementLinkedList):
            raise TypeError(
                "ElementLinkedList.previous: parameter value must be an "
                f"ElementLinkedList, got a(n) {type(value).__name__}."
            )
        self._previous = value

    @property
    def next(self) -> ElementLinkedList:
        """"""
        return self._next

    @next.setter
    def next(self, value: ElementLinkedList) -> None:
        """"""
        if not isinstance(value, ElementLinkedList):
            raise TypeError(
                "ElementLinkedList.next: parameter value must be an "
                f"ElementLinkedList, got a(n) {type(value).__name__}."
            )
        self._next = value

    def __str__(self) -> str:
        """Get the string representing the object."""
        return str(self.value)


if __name__ == '__main__':
    pass