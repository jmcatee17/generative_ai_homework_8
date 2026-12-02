"""A small recursive-descent parser for the language in arith.gbnf.
Used to check that every constrained output really is in the language.

Run:  python arith_check.py
Expected: arith_check: all 12 cases pass"""
import re

TOKEN = re.compile(r"\s*(\d+(?:\.\d+)?|[-+*/()])")


def parses(text: str) -> bool:
    tokens, pos = [], 0
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            return False
        tokens.append(m.group(1))
        pos = m.end()
    i = 0

    def peek():
        return tokens[i] if i < len(tokens) else None

    def factor():
        nonlocal i
        t = peek()
        if t is None:
            return False
        if t == "(":
            i += 1
            if not expr() or peek() != ")":
                return False
            i += 1
            return True
        if t[0].isdigit():
            i += 1
            return True
        return False

    def term():
        nonlocal i
        if not factor():
            return False
        while peek() in ("*", "/"):
            i += 1
            if not factor():
                return False
        return True

    def expr():
        nonlocal i
        if not term():
            return False
        while peek() in ("+", "-"):
            i += 1
            if not term():
                return False
        return True

    return bool(tokens) and expr() and i == len(tokens)


if __name__ == "__main__":
    good = ["1", "2 + 3", "(1 + 2) * 3", "((4))/2.5 - 1", "10 / (3 - (2 + 1))"]
    bad = ["", "1 +", "(1 + 2", "2 ** 3", "x + 1", "1 2", ")("]
    assert all(parses(s) for s in good), [s for s in good if not parses(s)]
    assert not any(parses(s) for s in bad), [s for s in bad if parses(s)]
    print("arith_check: all", len(good) + len(bad), "cases pass")
