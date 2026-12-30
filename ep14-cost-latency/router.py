import re

from prices import BIG, SMALL

# Rules first: cheap, fast, and easy to read at 2am.
EASY = re.compile(r"(?i)\bstatus\b|\bapproved yet\b|\bbeen paid\b|\bdeductible on\b|\bphone hours\b|\bhow long\b|\bby email\b")
HARD = re.compile(r"(?i)\bwhat's covered\b|\bhow much could\b|\bwill you pay\b|\bwhat can i claim\b")


def route(question):
    if HARD.search(question) or len(question) > 120:
        return BIG, "complex"
    if EASY.search(question):
        return SMALL, "simple"
    return BIG, "unsure"  # low confidence goes to the big model, never the small one
