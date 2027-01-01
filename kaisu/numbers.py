"""Numbers (CLD-35): digit + power, from the largest; «one» is not said before ten, hundred, thousand or a million."""
C = 'zero one two three four five six seven eight nine'.split()
POT = [(10 ** 6, 'million'), (1000, 'thousand'), (100, 'hundred'), (10, 'ten')]
VALOR = {**{c: i for i, c in enumerate(C)}, **{n: v for v, n in POT}}


def say(n):
    """integer or decimal (as text or number) -> list of roots"""
    s = str(n).replace(',', '')
    if s.startswith('-'):
        return ['opp'] + say(s[1:])
    if '.' in s:
        a, b = s.split('.'); return say(int(a)) + ['point'] + [C[int(x)] for x in b]
    n = int(s)
    if n < 10:
        return [C[n]]
    o = []
    for v, p in POT:
        q, n = divmod(n, v)
        if q:
            o += ([] if q == 1 else say(q)) + [p]
    return o + ([C[n]] if n else [])


def read(p):
    """list of roots -> number; rejects anything that breaks the rule"""
    if 'point' in p:
        k = p.index('point'); return float(str(read(p[:k])) + '.' + ''.join(str(VALOR[x]) for x in p[k + 1:]))
    def grupo(q):
        if not q: return None
        if q == ['zero']: return 0
        for v, n in POT:
            if n in q:
                k = len(q) - 1 - q[::-1].index(n) if v == 10 ** 6 else q.index(n)
                a = grupo(q[:k]) if k else 1; b = grupo(q[k + 1:]) if k + 1 < len(q) else 0
                return a * v + b
        if len(q) != 1: raise ValueError(q)
        return VALOR[q[0]]
    r = grupo(list(p))
    if say(r) != list(p): raise ValueError(f'badly formed number: {" ".join(p)}')
    return r
