import sys
from copy import deepcopy
from dataclasses import dataclass
from typing import TextIO, Iterator, Self, Any

from algoritmia.schemes.bab_scheme import BabDecisionSequence, bab_min_solve
from algoritmia.utils import infinity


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

# Tipos ----------------------------------------------------------------------

type Board = list[list[int]]
type Data = Board

type Decision = str
type Result = str

type State = Any
type Score = ...


# Funciones principales ------------------------------------------------------

def read_data(f: TextIO) -> Data:
    board: Board = [[],[],[]]
    i = 0
    for line in f.readlines():
        line.rstrip('\n')
        for char in line.strip():
            if char in '012345678':
                board[i].append(int(char))
        i += 1
    return board

def process(data: Data) -> Result:
    @dataclass
    class Extra:
        board: list[list[int]]
        decisions: str
    class ProblemBDS(BabDecisionSequence[Decision,Extra,int]):
        def calculate_pes_bound(self) -> int:
            return infinity

        def calculate_opt_bound(self) -> int:
            ideal = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]
            total = 0
            for fila in range(3):
                for col in range(3):
                    n = self.extra.board[fila][col]
                    if n != 0:
                        f, c = pos(ideal, n)
                        total += abs(fila - f) + abs(col - c)
            return total + len(self)

        def is_solution(self) -> bool:
            return self.extra.board == [[1,2,3],[4,5,6],[7,8,0]]

        def successors(self) -> Iterator[Self]:
            fila, columna = pos(self.extra.board,0)

            for permitido in allowed(fila, columna):
                if permitido == "U" and self.extra.decisions[-1]!="D":
                    new_board = deepcopy(self.extra.board)
                    new_board[fila][columna] = new_board[fila-1][columna]
                    new_board[fila - 1][columna] = 0
                    yield self.add_decision("U", Extra(new_board, self.extra.decisions+"U"))
                elif permitido == "D" and self.extra.decisions[-1]!="U":
                    new_board = deepcopy(self.extra.board)
                    new_board[fila][columna] = new_board[fila +1][columna]
                    new_board[fila +1][columna] = 0
                    yield self.add_decision("D", Extra(new_board, self.extra.decisions + "D"))
                elif permitido == "L" and self.extra.decisions[-1]!="R":
                    new_board = deepcopy(self.extra.board)
                    new_board[fila][columna] = new_board[fila][columna-1]
                    new_board[fila][columna-1] = 0
                    yield self.add_decision("L", Extra(new_board, self.extra.decisions + "L"))
                elif permitido == "R" and self.extra.decisions[-1]!="L":
                    new_board = deepcopy(self.extra.board)
                    new_board[fila][columna] = new_board[fila][columna+1]
                    new_board[fila][columna+1] = 0
                    yield self.add_decision("R", Extra(new_board, self.extra.decisions + "R"))


        def state(self) ->State:
            return (tuple(self.extra.board[0]), tuple(self.extra.board[1]), tuple(self.extra.board[2]))

    initial_ds = ProblemBDS(Extra(data, " "))
    score, sol_ds = bab_min_solve(initial_ds)
    return sol_ds.extra.decisions[1:]

def pos(board:Board, n: int) -> tuple[int, int]:
    if n in board[0]: fila = 0
    elif n in board[1]: fila = 1
    else: fila =2
    if n== board[fila][0]: columna = 0
    elif n== board[fila][1]: columna = 1
    else: columna = 2
    return fila, columna

def allowed(fila:int, columna:int) -> str:
    r: list[str] = []
    if fila == 0: r.append("D")
    elif fila == 2: r.append("U")
    else:
        r.append("D")
        r.append("U")

    if columna == 0: r.append("R")
    elif columna == 2: r.append("L")
    else:
        r.append("R")
        r.append("L")
    return r

def show_result(result: Result):
    print(result)

# Programa principal ------------------------------------------------------

if __name__ == '__main__':
    data0 = read_data(sys.stdin)
    result0 = process(data0)
    show_result(result0)
