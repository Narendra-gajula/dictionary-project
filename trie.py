# trie.py

from __future__ import annotations
from typing import Dict, List

class TrieNode:
    """A node in the Trie structure."""
    def __init__(self):
        self.children: Dict[str, TrieNode] = {}
        self.is_end: bool = False

class Trie:
    """A Trie data structure for efficient prefix-based searching."""
    def __init__(self):
        """Initializes the Trie with a root node."""
        self.root: TrieNode = TrieNode()

    def insert(self, word: str) -> None:
        """Inserts a word into the Trie."""
        curr = self.root
        for ch in word:
            curr = curr.children.setdefault(ch, TrieNode())
        curr.is_end = True

    def search(self, word: str) -> bool:
        """
        Searches for an exact word in the Trie.
        Returns True if the word exists, False otherwise.
        """
        curr = self.root
        for ch in word:
            if ch not in curr.children:
                return False
            curr = curr.children[ch]
        return curr.is_end

    def starts_with(self, prefix: str, limit: int | None = None) -> List[str]:
        """
        Finds all words in the Trie that start with the given prefix.
        An optional limit can be set on the number of results.
        """
        curr = self.root
        for ch in prefix:
            if ch not in curr.children:
                return []
            curr = curr.children[ch]
        
        results = []
        self._collect_all_words(curr, prefix, results, limit)
        return results

    def _collect_all_words(self, node: TrieNode, prefix: str, results: List[str], limit: int | None) -> None:
        """Recursively collects words from a given node."""
        if limit is not None and len(results) >= limit:
            return

        if node.is_end:
            results.append(prefix)

        for ch, child in sorted(node.children.items()): # sorted() for alphabetical results
            if limit is not None and len(results) >= limit:
                break
            self._collect_all_words(child, prefix + ch, results, limit)