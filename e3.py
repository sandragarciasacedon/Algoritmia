import sys
from copy import deepcopy
from dataclasses import dataclass
from typing import TextIO, Self, Iterator, Any
from algoritmia.schemes.bt_scheme import DecisionSequence, bt_solutions, bt_vc_solutions, State, \
    max_solution


# --- BEGIN Comprobamos las versiones de Python y algoritmia ---

def _check_environment(min_py: tuple[int, ...], min_alg: tuple[int, ...]):
    # Comprueba la versión de Python
    if sys.version_info < min_py:
        print(f"ERROR: Se requiere Python {'.'.join(map(str, min_py))} o superior (detectado {sys.version.split()[0]})")
        sys.exit(1)
    # Comprueba la versión de algoritmia
    try:
        from algoritmia import TVERSION
    except ModuleNotFoundError:
        print("ERROR: La biblioteca algoritmia no está instalada.", file=sys.stderr)
        sys.exit(1)
    except ImportError:
        TVERSION = (0, 0, 0)
    if TVERSION < min_alg:
        print(f"ERROR: Se requiere algoritmia >= {'.'.join(map(str, min_alg))}", file=sys.stderr)
        print("Puedes instalarla/actualizarla desde el terminal de PyCharm con este comando:", file=sys.stderr)
        print("    pip install algoritmia --upgrade", file=sys.stderr)
        sys.exit(1)

_check_environment((3, 12), (4, 0, 6))  # Versiones mínimas: python 3.12 y algoritmia 4.0.6

# --- END Comprobamos las versiones de Python y algoritmia ---

type Data = tuple[int, ...]
type Result = tuple[int, tuple[int, ...]]
type Decision = tuple[int, int]             #primer int puede ser 0,1,2 y segundo es el índice de la esmeralda que se suma

def read_data(f: TextIO) -> Data:
    v: list[int] = []
    for line in f:
        v.append(int(line))
    return tuple(v)

def process(data: Data) -> Result:
    @dataclass
    class Extra:
        m1:int     #int: suma de esmeraldas
        m2:int
        m3:int
        pos: int
        suma_total:int


    class Mineros(DecisionSequence[Decision, Extra]):
        def is_solution(self) -> bool:
            return self.extra.m1 == self.extra.m2 and self.extra.m2== self.extra.m3

        def successors(self) -> Iterator[Self]:
            mayor_suma_actual = max(self.extra.m1, self.extra.m2, self.extra.m3)
            minima_suma_actual = min(self.extra.m1, self.extra.m2, self.extra.m3)

            if mayor_suma_actual - minima_suma_actual > self.extra.suma_total:
                return

            if self.extra.pos < len(v):
                valor = v[self.extra.pos]
                resto = self.extra.suma_total - valor



                yield self.add_decision((0,self.extra.pos), Extra(self.extra.m1+valor, self.extra.m2, self.extra.m3, self.extra.pos+1, resto))
                if self.extra.m2 < self.extra.m1:
                    yield self.add_decision((1,self.extra.pos), Extra(self.extra.m1, self.extra.m2+valor, self.extra.m3, self.extra.pos+1,resto))
                if self.extra.m3 < self.extra.m1 and self.extra.m3 < self.extra.m2:
                    yield self.add_decision((2,self.extra.pos), Extra(self.extra.m1, self.extra.m2, self.extra.m3+valor, self.extra.pos+1, resto))
                yield self.add_decision((-1, self.extra.pos), Extra(self.extra.m1, self.extra.m2, self.extra.m3, self.extra.pos+1, resto))

        def state(self) -> State:
            m1, m2, m3 = self.extra.m1, self.extra.m2, self.extra.m3
            if m1 < m2: m1, m2 = m2, m1
            if m1 < m3: m1, m3 = m3, m1
            if m2 < m3: m2, m3 = m3, m2

            return (m3, m2, m1), self.extra.pos

    def f(decisions: tuple[Decision, ...]) -> int:
        m1 = m2 = m3 = 0
        for d,pos in decisions: #d=0,1,2,-1 y pos de la esmeralda
            if d == 0:
                m1 += v[pos]
            elif d == 1:
                m2 += v[pos]
            elif d == 2:
                m3 += v[pos]
        if m1==m2==m3: #es solucion
            return m1
        else:
            return -1

    v = data
    initial_ds = Mineros(Extra(0,0,0,0, sum(v)))
    all_sols = [sol_ds.decisions() for sol_ds in bt_vc_solutions(initial_ds)]
    best_sol = max_solution(all_sols, f) #devuelve solución óptima, y las decisiones de esta

    tupla_reparto: list[int] = [-1] *len(v)

    if best_sol is None:
        return 0, tupla_reparto

    valor, decisiones = best_sol

    for m, pos in decisiones:
        tupla_reparto[pos] = m

    return valor, tupla_reparto


def show_results(result: Result):
    miner_profit, distribution = result
    print(miner_profit)
    for m in [0, 1, 2, -1]:
        print(' '.join(str(i) for i, d in enumerate(distribution) if d == m))

if __name__ == '__main__':
    data0 = read_data(sys.stdin)
    result0 = process(data0)
    show_results(result0)
