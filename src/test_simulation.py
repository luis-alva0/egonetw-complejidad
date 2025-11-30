import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'model'))
from model.model import Grafo

def test_simulation():
    g = Grafo()
    # Grafo puente: 0-1-2-3
    # Si quito 1, queda {0} y {2,3}.
    edges = [(0,1), (1,2), (2,3)]
    for u, v in edges:
        g.agregar_arista(u, v)
        
    print("--- Test Simulación (Remoción de Nodos) ---")
    print(f"Grafo original: {g}")
    
    nodos_a_eliminar = [1]
    subgrafo = g.crear_subgrafo_sin_nodos(nodos_a_eliminar)
    
    print(f"Subgrafo tras eliminar {nodos_a_eliminar}: {subgrafo}")
    
    # Verificar que 1 no está
    assert 1 not in subgrafo.obtener_nodos()
    assert 0 in subgrafo.obtener_nodos()
    assert 2 in subgrafo.obtener_nodos()
    
    # Verificar componentes
    comps = subgrafo.obtener_componentes_conexas()
    print(f"Componentes resultantes: {comps}")
    
    # Esperado: [[0], [2, 3]] (orden no garantizado)
    assert len(comps) == 2
    
    # Verificar que arista 0-1 no existe
    vecinos_0 = subgrafo.obtener_vecinos(0)
    assert 1 not in vecinos_0
    
    print("Simulación OK")

if __name__ == "__main__":
    test_simulation()
