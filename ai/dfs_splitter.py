"""
ai/dfs_splitter.py - SEARCH ALGORITHM 2: Depth-First Search with backtracking

Problem : spammers join words so the filter never sees them on their own
          "clickhereforfreemoney" -> "click here for free money"

Search formulation
  State      : how much of the text has been split so far (a position)
  Action     : take a dictionary word that starts at that position
  Goal test  : the whole text has been split
  Backtrack  : if the rest of the text can't be split, undo the last word
               and try a shorter one

Why DFS?  We only need ONE valid split. DFS follows one choice all the way
to the end, and only backtracks when it gets stuck. Trying the LONGEST word
first means the first split found uses big, sensible words.
"""

from ai.dictionary import is_word


def dfs_split(text, trace=False):
    """
    Returns a list of words, or None if the text can't be split.
    With trace=True returns (result, steps) - a readable log of the search.
    """
    steps = []
    dead_ends = set()                   # positions already known to fail

    def dfs(start, depth):
        if start == len(text):          # goal: everything has been split
            return []
        if start in dead_ends:
            return None

        for end in range(len(text), start, -1):        # longest word first
            piece = text[start:end]
            if is_word(piece):
                if trace:
                    steps.append("  " * depth + f"try '{piece}'")
                rest = dfs(end, depth + 1)              # go deeper
                if rest is not None:
                    return [piece] + rest
                if trace:
                    steps.append("  " * depth + f"backtrack from '{piece}'")

        dead_ends.add(start)
        return None

    result = dfs(0, 0)
    return (result, steps) if trace else result


if __name__ == "__main__":
    for text in ["clickhereforfreemoney", "winbigcash", "limitedoffer"]:
        result, steps = dfs_split(text, trace=True)
        print(text, "->", result)
        print("\n".join(steps), "\n")
