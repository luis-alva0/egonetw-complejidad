import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'model'))
from model.model import Grafo

def test_algorithms():
    g = Grafo()
    # Crear un grafo pequeño para pruebas
    # 0-1-2
    # |   |
    # 3   4
    # Componente aislada: 5-6
    edges = [(0,1), (1,2), (0,3), (2,4), (5,6)]
    for u, v in edges:
        g.agregar_arista(u, v)
    
    print("--- Test BFS ---")
    dists = g.bfs(0)
    print(f"Distancias desde 0: {dists}")
    # Esperado: {0:0, 1:1, 3:1, 2:2, 4:3} (5 y 6 no alcanzables)
    assert dists[0] == 0
    assert dists[1] == 1
    assert dists[2] == 2
    assert dists[4] == 3
    assert 5 not in dists
    print("BFS OK")

    print("\n--- Test UFDS (Componentes Conexas) ---")
    comps = g.obtener_componentes_conexas()
    print(f"Componentes encontradas: {comps}")
    # Esperado: 2 componentes. {0,1,2,3,4} y {5,6}
    assert len(comps) == 2
    lens = sorted([len(c) for c in comps])
    assert lens == [2, 5]
    print("UFDS OK")

    print("\n--- Test Floyd-Warshall (Subgrafo) ---")
    # Probamos en el subgrafo {0, 1, 2}
    subset = [0, 1, 2]
    dist_matrix, node_map = g.floyd_warshall(subset)
    print("Matriz de distancias (0, 1, 2):")
    for row in dist_matrix:
        print(row)
    
    # 0-1 dist 1
    # 1-2 dist 1
    # 0-2 dist 2 (camino 0-1-2)
    idx0, idx1, idx2 = node_map[0], node_map[1], node_map[2]
    assert dist_matrix[idx0][idx1] == 1
    assert dist_matrix[idx1][idx2] == 1
    assert dist_matrix[idx0][idx2] == 2
    print("Floyd-Warshall OK")

if __name__ == "__main__":
    test_algorithms()
