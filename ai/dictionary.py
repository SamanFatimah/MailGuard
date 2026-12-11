"""
ai/dictionary.py - The word list used by BFS and DFS.

BFS and DFS need to know which strings are REAL words (their goal test).
We start with common English + typical spam words, and train.py adds every
frequent word from the dataset.
"""

BASE_WORDS = """
a i am an and are as at be been but by can could did do does for from get got
had has have he her here him his how if in into is it its just like me more my
no not now of on one or our out over please so some than that the their them
then there these they this to up us was we were what when where which who why
will with would you your yours all any about after again also always another
back because before best better big both call came come day days dear did down
each even every find first free friend go going good great hello help hi home
hope know last let life little long look love made make many may meet message
money month more most much must name need new next night nothing number off
offer old only open other own part people phone place price really right said
same say see send sent should show since small start still stop sure take tell
thank thanks thing think time today together too try two under until use very
want way week well went while win work world year years yes yet already around
attached attachment agenda budget class course deadline discuss document draft
email exam feedback file files following forward group homework job lab lecture
lunch meeting minutes monday tuesday wednesday thursday friday saturday sunday
morning afternoon evening notes office plan presentation professor project
question questions regards reminder report review schedule semester slides
student students submit submission team teacher tomorrow update weekend
yesterday assignment university campus dinner family mom dad birthday party
photos trip ticket tickets flight hotel reservation confirm confirmation
account bank card cash cheap claim click congratulations credit deal discount
dollar dollars earn exclusive expire expires fast gift guaranteed income
investment limited loan lottery million millions offer order password pharmacy
pills prize promotion purchase rich risk sale save selected special subscribe
unsubscribe urgent verify viagra winner winning won bonus casino bitcoin crypto
cheap weight loss buy act instant approved apply cost lowest rate rates refund
reward rewards secret amazing incredible miracle trial unlimited instantly
access security suspended login link visit website online here now hurry
""".split()

DICTIONARY = set(BASE_WORDS)


def add_words(words):
    """Add extra words (e.g. from the training dataset) to the dictionary."""
    DICTIONARY.update(w for w in words if w.isalpha() and 2 <= len(w) <= 20)


def remove_word(word):
    DICTIONARY.discard(word)


def is_word(word):
    """Goal test for BFS and DFS: is this a real word?"""
    return word in DICTIONARY and (len(word) > 1 or word in ("a", "i"))
