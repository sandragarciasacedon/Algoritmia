import sys
from typing import TextIO
from algoritmia.viewers.labyrinth_viewer import LabyrinthViewer
from algoritmia.datastructures.mergefindsets import MergeFindSet
from algoritmia.datastructures.queues import Fifo

from random import shuffle, seed


# --- Comprobamos las versiones de Python y algoritmia ---

def _check_environment(min_py: tuple[int, ...], min_alg: tuple[int, ...]):
    # Comprueba la versión de Python
    if sys.version_info < min_py:
        print(f"Error: Se requiere Python {'.'.join(map(str, min_py))} o superior (detectado {sys.version.split()[0]})")
        sys.exit(1)
    # Comprueba la versión de algoritmia
    try:
        from algoritmia import TVERSION
    except ModuleNotFoundError:
        print("La biblioteca algoritmia no está instalada.")
        sys.exit(1)
    except ImportError:
        TVERSION = (0, 0, 0)
    if TVERSION < min_alg:
        print(f"Error: Se requiere algoritmia >= {'.'.join(map(str, min_alg))}")
        sys.exit(1)

_check_environment((3, 12), (3, 1, 4))  # Versiones mínimas: python 3.12 y algoritmia 3.1.4

# ---- Importamos de la biblioteca algoritmia ---

from algoritmia.datastructures.graphs import UndirectedGraph, WeightingFunction

# --- Tipos ----

type Vertex = tuple[int, int]
type Edge = tuple[Vertex, Vertex]
type Path = list[Vertex]

# Tipo para las instancias (ver apartado 2.2 del enunciado)
type Data = tuple[int, int, int, int, UndirectedGraph[Vertex]]

# Tipo para los resultados (ver apartado 2.2 del enunciado)
type Result = tuple[Vertex, int, Path, Path]

# --- Funciones auxiliares ---

# Convierte un camino (lista de vértices) en un string con el formato indicado en
# el apartado 2.2 del enunciado.
def _path2str(path: list[Vertex]) -> str:
    return ' # '.join(f'{t[0]} {t[1]}' for t in path)

# --- Funciones ---

# - Recibe un descriptor de fichero de texto que contiene una instancia del problema
#   en el formato descrito en el apartado 1.2 del enunciado.
# - Devuelve la instancia como un objeto de tipo Data.
def read_data(f: TextIO) -> Data:
    #X calorias sin tesoro, Y calorias con tesoro
    X, Y = tuple(int(s) for s in f.readline().split())
    #Dimensiones del laberinto
    n_rows, n_cols = tuple(int(s) for s in f.readline().split())
    #Lista de los pasillos
    pasillos: list[(Vertex,Vertex)] = []
    for linea in f:
        nums = [int(s) for s in linea.split()]
        a = nums[0], nums[1]
        b = nums[2], nums[3]
        pasillos.append((a,b))

    lab_graph = create_labyrinth(n_rows, n_cols, pasillos)
    #print("He salido del bucle")
    #lv = LabyrinthViewer(lab_graph, 1024,768,10)
    #lv.run()

    return (X,Y, n_rows, n_cols, lab_graph)


#Auxiliar para crear laberintos - copiada AV
def create_labyrinth(rows: int, cols: int, pasillos:list[(Vertex,Vertex)],  n:int=0) -> UndirectedGraph[Vertex]:
    vertices: list[Vertex] = [(row, col) for row in range(rows) for col in range(cols)]
    mfs: MergeFindSet[Vertex] = MergeFindSet()
    for v in vertices:
        mfs.add(v)
    edges = [((row, col), (row + 1, col)) for row in range(rows - 1) for col in range(cols)]
    edges.extend([((row, col), (row, col + 1)) for row in range(rows) for col in range(cols - 1)])
    shuffle(edges)
    corridors = pasillos
    for (u, v) in edges:
        if mfs.find(u) != mfs.find(v):
            mfs.merge(u, v)
            if (u,v) not in corridors: corridors.append((u, v))
        elif n > 0:
            n -= 1
            if (u,v) not in corridors: corridors.append((u, v))
    return UndirectedGraph(E=corridors)


# - Recibe un objeto de tipo Data con la instancia del problema.
# - Devuelve el resultado como un objeto de tipo Result.
def process(data: Data) -> Result:
    X, Y, n_rows, n_cols, lab_graph = data
    #matriz:list[list[int]] = [[-1 for row in range(n_cols)] for col in range(n_rows)]
    salida:Vertex = (n_rows-1, n_cols-1)
    entrada: Vertex = 0,0

    mayor_distancia = Y*len(path_recover(bf_search(lab_graph, entrada, salida), salida))
    treasure_pos: Vertex = entrada
    
    seen : set[Vertex] = {entrada}
    queue: Fifo[Vertex] = Fifo([entrada])

    while len(queue) > 0:
        vertice = queue.pop()
        for sucesor in lab_graph.succs(vertice):
            if sucesor not in seen:
                seen.add(sucesor)
                queue.push(sucesor)
                camino1 = path_recover(bf_search(lab_graph, entrada, sucesor), sucesor)
                camino2 = path_recover(bf_search(lab_graph, sucesor, salida), salida)
                distancia = X*len(camino1) + Y*len(camino2)
                if distancia >= mayor_distancia: 
                    mayor_distancia = distancia
                    treasure_pos = sucesor
    
    path1 = path_recover(bf_search(lab_graph, entrada, treasure_pos), treasure_pos)
    path2 = path_recover(bf_search(lab_graph, treasure_pos, salida), salida)
    
    return (treasure_pos, mayor_distancia, path1, path2)

#Funciones auxiliares
def bf_search(g: UndirectedGraph[Vertex], source: Vertex, target: Vertex) -> list[Edge]:
    queue: Fifo[Vertex] = Fifo([source])
    seen: set[Vertex] = {source}
    edges: list[Edge[Vertex]] = [(source,source)] #empezamos con la arista fantasma
    while len(queue) > 0:
        u = queue.pop()
        if u == target:
            break #parar cuando lleguemos a target
        for v in g.succs(u):
            if v not in seen:
                seen.add(v)
                queue.push(v)
                edges.append((u,v))
    return edges

def path_recover(edges: list[Edge],target: Vertex) -> list[Vertex]:
    #construir bp
    bp: dict[Vertex, Vertex] = dict((v, u) for (u, v) in edges)

    #usar bp para recuperar el camino
    v = target
    path = [v]
    while bp[v] != v:
        v = bp[v]
        path.append(v)
    path.reverse()
    return path




# - Recibe un objeto de tipo Result con el resultado del problema.
# - Muestra la salida en el formato que se indica en el apartado 1.3 del enunciado
def show_results(result: Result):
    (row, col), total_cal, path1, path2 = result
    print(row, col)
    print(total_cal)
    print(_path2str(path1))
    print(_path2str(path2))

# --- Programa principal ---

if __name__ == '__main__':
    data0 = read_data(sys.stdin)
    #print(data0)
    result0 = process(data0)
    show_results(result0)
