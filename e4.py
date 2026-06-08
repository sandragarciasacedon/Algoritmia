import sys
from typing import TextIO

type Data = list[bool]
type Result = list[int]

def read_data(f: TextIO) -> Data:               #HECHO!!! :D
    linea = f.readline().rstrip('\n')
    pila: list[bool] = []
    for c in linea:
        if c == 'u': pila.append(True)
        else: pila.append(False)
    return pila

def process(data: Data) -> Result:
    sol: list[int] = []

    if len(data) == 0: return sol
    elif len(data) == 1:
        if data[0]: return sol
        else:
            sol.append(1)
            return sol

    for i in range(len(data)-1):
        if data[i] != data[i+1]: sol.append(i+1)

    if not data[len(data) - 1]:  sol.append(len(data))
    return sol

def show_result(result: Result):
    for n in result:
        print(n)


if __name__ == "__main__":
    data0 = read_data(sys.stdin)
    result0 = process(data0)
    show_result(result0)
