from __future__ import annotations
from dataclasses import dataclass, field
from collections import deque



@dataclass
class Transition:
    from_state: int
    symbol: str | None
    to_state: int


@dataclass
class NFA:
    start:       int
    accept:      int
    transitions: list[Transition] = field(default_factory=list)
    state_count: int = 0



class NFABuilder:
    def __init__(self) -> None:
        self._next_state: int = 0
        self._pattern:    str = ""
        self._pos:        int = 0

    def _new_state(self) -> int:
        s = self._next_state
        self._next_state += 1
        return s

    def _make_char(self, c: str) -> NFA:
        start  = self._new_state()
        accept = self._new_state()
        return NFA(start, accept, [Transition(start, c, accept)])

    def _make_concat(self, a: NFA, b: NFA) -> NFA:
        a.transitions += b.transitions
        a.transitions.append(Transition(a.accept, None, b.start))
        a.accept = b.accept
        return a

    def _make_union(self, a: NFA, b: NFA) -> NFA:
        start  = self._new_state()
        accept = self._new_state()
        transitions = (
            a.transitions + b.transitions + [
                Transition(start,    None, a.start),
                Transition(start,    None, b.start),
                Transition(a.accept, None, accept),
                Transition(b.accept, None, accept),
            ]
        )
        return NFA(start, accept, transitions)

    def _make_star(self, a: NFA) -> NFA:
        start  = self._new_state()
        accept = self._new_state()
        a.transitions += [
            Transition(start,    None, a.start),
            Transition(start,    None, accept),
            Transition(a.accept, None, a.start),
            Transition(a.accept, None, accept),
        ]
        return NFA(start, accept, a.transitions)

    def _make_plus(self, a: NFA) -> NFA:
        """a+  — one or more  (= a · a*)."""
        star = self._make_star(NFA(a.start, a.accept, list(a.transitions)))
        start = self._new_state()
        transitions = a.transitions + star.transitions + [
            Transition(start,    None, a.start),
            Transition(a.accept, None, star.start),
        ]
        return NFA(start, star.accept, transitions)

    def _make_question(self, a: NFA) -> NFA:
        """a?  — zero or one."""
        start  = self._new_state()
        accept = self._new_state()
        a.transitions += [
            Transition(start,    None, a.start),
            Transition(start,    None, accept),  
            Transition(a.accept, None, accept),
        ]
        return NFA(start, accept, a.transitions)



    def _parse_atom(self) -> NFA:
        if self._pos >= len(self._pattern):
            raise SyntaxError("Unexpected end of pattern")

        if self._pattern[self._pos] == "(":
            self._pos += 1                        
            n = self._parse_expr()
            if self._pos >= len(self._pattern) or self._pattern[self._pos] != ")":
                raise SyntaxError("Missing closing ')'")
            self._pos += 1                        
            return n

        if self._pattern[self._pos] == "\\" and self._pos + 1 < len(self._pattern):
            self._pos += 1
            c = self._pattern[self._pos]
            self._pos += 1
            return self._make_char(c)

        c = self._pattern[self._pos]
        self._pos += 1
        return self._make_char(c)

    def _parse_factor(self) -> NFA:
        atom = self._parse_atom()
        if self._pos < len(self._pattern):
            ch = self._pattern[self._pos]
            if ch == "*":
                self._pos += 1
                return self._make_star(atom)
            if ch == "+":
                self._pos += 1
                return self._make_plus(atom)
            if ch == "?":
                self._pos += 1
                return self._make_question(atom)
        return atom

    def _parse_term(self) -> NFA:
        result = self._parse_factor()
        while (self._pos < len(self._pattern) and
               self._pattern[self._pos] not in ("|", ")")):
            result = self._make_concat(result, self._parse_factor())
        return result

    def _parse_expr(self) -> NFA:
        result = self._parse_term()
        while self._pos < len(self._pattern) and self._pattern[self._pos] == "|":
            self._pos += 1
            result = self._make_union(result, self._parse_term())
        return result

    def build(self, pattern: str) -> NFA:
        self._pattern    = pattern
        self._pos        = 0
        self._next_state = 0
        n = self._parse_expr()
        n.state_count = self._next_state
        return n



class RegexEngine:
    def __init__(self) -> None:
        self._nfa:      NFA  = NFA(0, 0)
        self._compiled: bool = False


    def _epsilon_closure(self, states: set[int]) -> set[int]:
        closure = set(states)
        queue   = deque(states)
        while queue:
            cur = queue.popleft()
            for t in self._nfa.transitions:
                if t.from_state == cur and t.symbol is None:
                    if t.to_state not in closure:
                        closure.add(t.to_state)
                        queue.append(t.to_state)
        return closure


    def _move(self, states: set[int], c: str) -> set[int]:
        return {t.to_state for t in self._nfa.transitions
                if t.from_state in states and t.symbol == c}


    def compile(self, pattern: str) -> bool:
        try:
            self._nfa      = NFABuilder().build(pattern)
            self._compiled = True
            return True
        except Exception:
            self._compiled = False
            return False

    def match(self, text: str) -> bool:
        if not self._compiled:
            return False
        current = self._epsilon_closure({self._nfa.start})
        for ch in text:
            current = self._epsilon_closure(self._move(current, ch))
            if not current:
                return False
        return self._nfa.accept in current



def main() -> None:
    pattern = input("Enter regex pattern: ").strip()

    engine = RegexEngine()
    if not engine.compile(pattern):
        print("Invalid pattern!")
        return

    while True:
        text = input("Enter input string to validate: ").strip()
        if engine.match(text):
            print(f'Result: VALID  ("{text}" matches pattern "{pattern}")')
        else:
            print(f'Result: INVALID ("{text}" does not match pattern "{pattern}")')

        again = input("Test another string? (y/n): ").strip().lower()
        if again != "y":
            break


if __name__ == "__main__":
    main()
