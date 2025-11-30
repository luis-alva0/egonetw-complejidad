import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'model'))
from model.model import Grafo

def test_advanced():
    g = Grafo()
    # Grafo con punto de articulación
    # 0-1-2
    # | /
    # 3
    # |
    # 4
    # Aquí 3 es un punto de articulación porque conecta {4} con {0,1,2}
    # También 0 es punto de articulación si consideramos 0-3 como puente hacia 4? No, 3 es el único camino a 4.
    # Espera:
    # 0-1, 1-2, 2-0 (triángulo)
    # 0-3
    # 3-4
    # Si quito 3, 4 queda aislado. 3 es AP.
    # Si quito 0, {1,2} siguen conectados entre sí, y 3 sigue conectado a 4. Pero 3 se desconecta de {1,2} si 0 era el único camino.
    # En el triángulo 0-1-2, cualquiera conecta.
    # Aristas: (0,1), (1,2), (2,0), (0,3), (3,4)
    
    edges = [(0,1), (1,2), (2,0), (0,3), (3,4)]
    for u, v in edges:
        g.agregar_arista(u, v)
        
    print("--- Test DFS ---")
    visited = g.dfs(0)
    print(f"Visitados desde 0: {visited}")
    assert len(visited) == 5
    print("DFS OK")
    
    print("\n--- Test Puntos de Articulación ---")
    aps = g.encontrar_puntos_articulacion()
    print(f"Puntos de Articulación encontrados: {aps}")
    
    # Análisis manual:
    # Quitar 4: queda {0,1,2,3} conexo. No es AP.
    # Quitar 3: queda {4} y {0,1,2}. SEPARA. 3 es AP.
    # Quitar 0: queda {1,2} conexo, y {3,4} conexo. Pero {1,2} y {3,4} NO están conectados entre sí. 0 es AP.
    # Quitar 1: queda {0,2,3,4} conexo (2-0-3-4). No es AP.
    # Quitar 2: queda {0,1,3,4} conexo (1-0-3-4). No es AP.
    # Esperados: 0 y 3.
    
    assert 3 in aps
    assert 0 in aps
    assert 4 not in aps
    print("Puntos de Articulación OK")

if __name__ == "__main__":
    test_advanced()
