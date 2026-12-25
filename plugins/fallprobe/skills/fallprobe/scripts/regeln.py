"""Endliche Suchräume für Zeitfolgen und Ziffernschlösser."""
from collections import Counter
from itertools import permutations


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and value.strip() == value and bool(value)


def population(data):
    kind = data.get("art")
    if kind == "folge":
        names = data.get("ereignisse")
        require(isinstance(names, dict) and 3 <= len(names) <= 7
                and all(k in list("ABCDEFG") and text(v) for k, v in names.items())
                and len(set(v.casefold() for v in names.values())) == len(names),
                "3 bis 7 unterschiedliche Ereignisse mit Kennbuchstaben A bis G erforderlich.")
        symbols, size = sorted(names), len(names)
    else:
        require(kind == "code", "Unbekannte Rätselart.")
        size = data.get("stellen")
        require(type(size) == int and size in (3, 4), "Drei oder vier Stellen angeben.")
        symbols = "0123456789"
    return {"".join(p) for p in permutations(symbols, size)}


def selection(data, clue, keys):
    if data["art"] == "folge":
        a, b = clue.get("a"), clue.get("b")
        require(text(a) and text(b) and a in data["ereignisse"] and b in data["ereignisse"] and a != b,
                "Zwei unterschiedliche bekannte Ereignisse angeben.")
        rules = {"vor": lambda d: d > 0, "direkt": lambda d: d == 1,
                 "abstand": lambda d: abs(d) > 1, "nebeneinander": lambda d: abs(d) == 1,
                 "zwischen": lambda d: abs(d) == 2}
        op = clue.get("regel")
        require(text(op) and op in rules, "Unbekannte zeitliche Beziehung.")
        return {p for p in keys if rules[op](p.index(b) - p.index(a))}
    guess, hit, other = (clue.get(k) for k in ("versuch", "treffer", "versetzt"))
    require(text(guess) and guess in keys, "Versuch mit passender Länge und verschiedenen Ziffern nötig.")
    require(type(hit) == type(other) == int and min(hit, other) >= 0 and hit + other <= len(guess),
            "Ungültige Trefferzahl.")
    return {p for p in keys if len(set(p).intersection(guess)) == hit + other
            and sum(a == b for a, b in zip(p, guess)) == hit}


def solve(data):
    for key in ("titel", "ort", "akte", "einleitung", "frage", "loesung", "ende"):
        require(text(data.get(key)), "Fehlender Text für " + key)
    clues = data.get("spuren")
    require(isinstance(clues, list) and 2 <= len(clues) <= 12, "2 bis 12 Spuren erforderlich.")
    keys = population(data)
    filters = []
    for i, clue in enumerate(clues):
        require(isinstance(clue, dict) and all(text(clue.get(k)) for k in ("titel", "text", "tipp", "grund")),
                f"Spur {i+1} ist unvollständig.")
        filters.append(selection(data, clue, keys))
    left = keys.intersection(*filters)
    require(left, "Widerspruch. Keine Lösung erfüllt alle Bedingungen.")
    require(len(left) == 1, f"Mehrdeutig. {len(left)} Lösungen.")
    require(data["loesung"] in left, "Lösungsschlüssel weicht vom Ergebnis ab.")
    omitted = [sorted(keys.intersection(*(filters[:i] + filters[i+1:]))) for i in range(len(filters))]
    redundant = [str(i+1) for i, group in enumerate(omitted) if len(group) < 2]
    require(not redundant, "Entbehrliche Spuren " + ", ".join(redundant))
    return {"eindeutig": next(iter(left)), "ohne_einzelne_spur": omitted, "suchraum": len(keys)}


def shortcut(rows, solution):
    """Erkennt, ob der eindeutige Häufigkeitstipp zufällig die richtige Lösung ist."""
    counts = [Counter(col) for col in zip(*rows.values())]
    scores = {k: sum(c[x] - 1 for c, x in zip(counts, row)) for k, row in rows.items()}
    return all(scores[solution] > v for k, v in scores.items() if k != solution)
