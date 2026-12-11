"""
ai/bfs_decoder.py - SEARCH ALGORITHM 1: Breadth-First Search

Problem : spammers disguise words so filters miss them
          "fr33" -> "free"    "c@$h" -> "cash"    "v1agra" -> "viagra"

Search formulation
  State      : a version of the word, e.g. "fr33"
  Start      : the word as written in the email
  Action     : replace ONE symbol with the letter it imitates (3 -> e, @ -> a ...)
  Goal test  : the state is a real dictionary word
  Path cost  : number of replacements

Why BFS?  BFS explores all 1-change words, then all 2-change words, and so on.
So the first real word it finds is the one that needs the FEWEST changes.
"""

from collections import deque

from ai.dictionary import is_word

# Symbol -> letters it can stand for
SUBSTITUTIONS = {
    "0": ["o"], "1": ["i", "l"], "3": ["e"], "4": ["a"], "5": ["s"],
    "7": ["t"], "8": ["b"], "9": ["g"], "@": ["a"], "$": ["s"],
    "!": ["i"], "|": ["l"], "+": ["t"],
}


def neighbours(state):
    """All words reachable by replacing exactly one symbol."""
    for i, ch in enumerate(state):
        for letter in SUBSTITUTIONS.get(ch, []):
            yield state[:i] + letter + state[i + 1:]


def bfs_decode(word, max_depth=5, trace=False):
    """
    Returns the decoded word, or None if no real word is found.
    With trace=True returns (result, levels) where levels[d] lists the
    states explored at depth d - useful to show BFS working in the viva.
    """
    queue = deque([(word, 0)])          # FIFO queue -> breadth first
    visited = {word}
    levels = {}

    while queue:
        state, depth = queue.popleft()
        levels.setdefault(depth, []).append(state)

        if is_word(state):              # goal test
            return (state, levels) if trace else state
        if depth == max_depth:
            continue

        for nxt in neighbours(state):   # expand
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, depth + 1))

    return (None, levels) if trace else None


def can_decode(token):
    """Only tokens that mix letters and look-alike symbols are worth searching."""
    return any(c.isalpha() for c in token) and any(c in SUBSTITUTIONS for c in token)


if __name__ == "__main__":
    for w in ["fr33", "c@$h", "w1n", "pr1ze"]:
        result, levels = bfs_decode(w, trace=True)
        print(f"{w:6} -> {result:6}   explored by level: {levels}")
