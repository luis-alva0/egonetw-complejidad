import sys
import os

# Agregar src al path para importar model
sys.path.append(os.path.join(os.path.dirname(__file__), 'model'))

from model.model import Grafo

def test_dataset():
    # Ruta al archivo en la raíz de app
    dataset_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'facebook_combined.txt.gz'))
    
    print(f"Buscando dataset en: {dataset_path}")
    
    g = Grafo()
    try:
        g.cargar_desde_archivo(dataset_path)
        print("\n--- Resultados de la Carga ---")
        print(f"Nodos cargados: {g.num_nodos}")
        print(f"Aristas cargadas: {g.num_aristas}")
        
        # Validación básica con datos esperados
        expected_nodes = 4039
        expected_edges = 88234
        
        if g.num_nodos == expected_nodes and g.num_aristas == expected_edges:
            print("¡ÉXITO! Los datos coinciden con lo esperado.")
        else:
            print(f"ADVERTENCIA: Los datos difieren de lo esperado (Nodos: ~{expected_nodes}, Aristas: ~{expected_edges})")
            
    except Exception as e:
        print(f"FALLO: Error al cargar el dataset: {e}")

if __name__ == "__main__":
    test_dataset()
