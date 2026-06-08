import sys
from typing import TextIO

from algoritmia.utils import infinity

type Data = tuple[int, list[int]]
type Result = tuple[int, int, int] | None


def read_data(f: TextIO) -> Data:
    m = int(f.readline())
    cotizaciones:list[int] = []
    for line in f:
        cotizaciones.append(int(line))
    return m, cotizaciones


def process(data: Data) -> Result:
    m, cotizaciones = data
    if len(cotizaciones) == 1 or monotono_decreciente(cotizaciones): return None

    def rec(start: int, end: int) -> Result:
        # is_simple
        if end - start == 1:
            # return trivial_solution
            ben = cotizaciones[end]-cotizaciones[start] #Aquí el beneficio no puede ser cero porque para vectores impares habrá fragmentos de tres en lugar de dos
            return ben, start, end

        else:
            # divide
            mid = (start + end) // 2
            best_left = rec(start, mid)
            best_right = rec(mid, end)

            # combine
            # mínimo a la izquierda
            min_left = cotizaciones[start]
            s2 = start
            for i in range(start + 1, mid + 1):
                if cotizaciones[i] < min_left:
                    min_left = cotizaciones[i]
                    s2 = i

            # máximo a la derecha
            max_right = cotizaciones[mid + 1]
            e2 = mid + 1
            for j in range(mid + 2, end + 1):
                if cotizaciones[j] > max_right:
                    max_right = cotizaciones[j]
                    e2 = j

            best_center = (max_right - min_left, s2, e2)

            return mejor_beneficio((best_left, best_center, best_right), m)

    a = rec(0, len(cotizaciones)-1)
    if a is None or a[0] < 0: return None
    return a

#Funciones auxiliares
def monotono_decreciente(cotizaciones: list[int]) -> bool:
    for i in range(len(cotizaciones)-1):
        if cotizaciones[i] < cotizaciones[i + 1]:
            return False
    return True

def mejor_beneficio(bests: tuple[Result, Result, Result], m: int) -> Result:
    v: list[Result] = []
    for n, start, end in bests:
        if end - start <= m:
            v.append((n, start, end))
    return max(v)


def show_result(result: Result):
    if result is None:
        print("NO PROFIT")
    else:
        print(" ".join(str(x) for x in result))


if __name__ == "__main__":
    data0 = read_data(sys.stdin)
    result0 = process(data0)
    show_result(result0)






