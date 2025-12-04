import os
import gzip
import sys

# Aumentar el límite de recursión para soportar DFS en grafos grandes (4000+ nodos)
sys.setrecursionlimit(10000)

class Grafo:
    def __init__(self):
        """
        Inicializa un grafo vacío usando listas de adyacencia.
        """
        self.adj_list = {}
        self.num_nodos = 0
        self.num_aristas = 0

    def cargar_desde_archivo(self, ruta_archivo):
        """
        Carga un grafo desde un archivo de texto donde cada línea es una arista "u v".
        Soporta archivos .txt y .gz.
        """
        if not os.path.exists(ruta_archivo):
            raise FileNotFoundError(f"El archivo {ruta_archivo} no fue encontrado.")

        print(f"Cargando grafo desde {ruta_archivo}...")
        try:
            # Determinar si es gzip o texto plano
            if ruta_archivo.endswith('.gz'):
                open_func = gzip.open
                mode = 'rt' # Read text mode
            else:
                open_func = open
                mode = 'r'

            with open_func(ruta_archivo, mode) as f:
                for linea in f:
                    partes = linea.strip().split()
                    if len(partes) >= 2:
                        try:
                            u = int(partes[0])
                            v = int(partes[1])
                            self.agregar_arista(u, v)
                        except ValueError:
                            continue # Saltar líneas mal formadas
            print(f"Carga completada: {self.num_nodos} nodos, {self.num_aristas} aristas.")
        except Exception as e:
            print(f"Error al leer el archivo: {e}")
            raise

    def agregar_arista(self, u, v):
        """
        Agrega una arista no dirigida entre los nodos u y v.
        """
        if u == v:
            return # Ignorar auto-bucles si los hubiera

        # Agregar nodos si no existen
        if u not in self.adj_list:
            self.adj_list[u] = []
            self.num_nodos += 1
        if v not in self.adj_list:
            self.adj_list[v] = []
            self.num_nodos += 1

        """
        Agregar arista (evitar duplicados si es necesario, pero para eficiencia asumimos 
        input limpio o manejamos en algoritmos) Para este dataset, asumimos que no hay 
        duplicados o que no afectan gravemente. Sin embargo, para ser estrictos con "no 
        dirigido", verificamos si ya existe.
        """
        if v not in self.adj_list[u]:
            self.adj_list[u].append(v)
            self.adj_list[v].append(u)
            self.num_aristas += 1

    def obtener_vecinos(self, nodo):
        """
        Retorna la lista de vecinos de un nodo.
        """
        return self.adj_list.get(nodo, [])

    def obtener_nodos(self):
        """
        Retorna una lista de todos los nodos en el grafo.
        """
        return list(self.adj_list.keys())

    def bfs(self, start_node):
        """
        Ejecuta BFS desde start_node para encontrar distancias a todos los nodos alcanzables.
        Retorna un diccionario {nodo: distancia}.
        """
        if start_node not in self.adj_list:
            return {}
        
        visitados = {start_node}
        distancias = {start_node: 0}
        cola = [start_node]
        
        idx = 0
        while idx < len(cola):
            u = cola[idx]
            idx += 1
            
            dist_u = distancias[u]
            
            for v in self.adj_list[u]:
                if v not in visitados:
                    visitados.add(v)
                    distancias[v] = dist_u + 1
                    cola.append(v)
        
        return distancias

    def obtener_camino_mas_corto(self, start_node, end_node):
        """
        Encuentra el camino más corto entre start_node y end_node usando BFS.
        Retorna una lista de nodos [start, ..., end] o None si no hay camino.
        """
        if start_node not in self.adj_list or end_node not in self.adj_list:
            return None
        
        if start_node == end_node:
            return [start_node]
            
        visitados = {start_node}
        parent = {start_node: None}
        cola = [start_node]
        
        idx = 0
        encontrado = False
        while idx < len(cola):
            u = cola[idx]
            idx += 1
            
            if u == end_node:
                encontrado = True
                break
            
            for v in self.adj_list[u]:
                if v not in visitados:
                    visitados.add(v)
                    parent[v] = u
                    cola.append(v)
        
        if encontrado:
            camino = []
            curr = end_node
            while curr is not None:
                camino.append(curr)
                curr = parent[curr]
            return camino[::-1] # Invertir para tener orden correcto
        else:
            return None

    def obtener_componentes_conexas(self):
        """
        Utiliza Union-Find (UFDS) para detectar componentes conexas.
        Retorna una lista de listas, donde cada sublista es una componente.
        """
        parent = {nodo: nodo for nodo in self.adj_list}
        rank = {nodo: 0 for nodo in self.adj_list}

        def find(i):
            if parent[i] != i:
                parent[i] = find(parent[i]) # Path compression
            return parent[i]

        def union(i, j):
            root_i = find(i)
            root_j = find(j)

            if root_i != root_j:
                # Union by rank
                if rank[root_i] < rank[root_j]:
                    parent[root_i] = root_j
                elif rank[root_i] > rank[root_j]:
                    parent[root_j] = root_i
                else:
                    parent[root_j] = root_i
                    rank[root_i] += 1
                return True
            return False

        # Unir nodos conectados
        for u in self.adj_list:
            for v in self.adj_list[u]:
                # Como es no dirigido, u-v y v-u son lo mismo.
                # Union maneja redundancia eficientemente.
                union(u, v)

        # Agrupar por raíz
        componentes = {}
        for nodo in self.adj_list:
            root = find(nodo)
            if root not in componentes:
                componentes[root] = []
            componentes[root].append(nodo)
        
        return list(componentes.values())

    def floyd_warshall(self, nodos_subset=None):
        """
        Ejecuta Floyd-Warshall para encontrar caminos mínimos entre todos los pares.
        Si nodos_subset es None, se ejecuta en todo el grafo (LENTO para >500 nodos).
        Si se pasa una lista de nodos, se ejecuta solo sobre ese subgrafo inducido.
        
        Retorna: (distancias, next_node)
        """
        if nodos_subset is None:
            nodos = self.obtener_nodos()
            print("ADVERTENCIA: Ejecutando Floyd-Warshall en todo el grafo. Esto puede tardar mucho.")
        else:
            nodos = nodos_subset

        # Mapeo de nodo a índice para la matriz
        nodo_a_idx = {nodo: i for i, nodo in enumerate(nodos)}
        n = len(nodos)
        inf = float('inf')

        # Inicializar matrices
        dist = [[inf] * n for _ in range(n)]
        
        # Distancia a sí mismo es 0
        for i in range(n):
            dist[i][i] = 0

        # Distancias iniciales basadas en aristas existentes en el subgrafo
        for u in nodos:
            if u in self.adj_list:
                for v in self.adj_list[u]:
                    if v in nodo_a_idx: # Solo si v está en el subset
                        i, j = nodo_a_idx[u], nodo_a_idx[v]
                        dist[i][j] = 1 # Grafo no ponderado, peso 1

        # Algoritmo FW
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        
        return dist, nodo_a_idx

    def dfs(self, start_node):
        """
        Ejecuta DFS desde start_node.
        Retorna un conjunto de nodos visitados.
        """
        visitados = set()
        stack = [start_node]
        
        while stack:
            u = stack.pop()
            if u not in visitados:
                visitados.add(u)
                """
                Agregar vecinos a la pila
                (en orden inverso para visitar en orden de lista si fuera necesario, 
                pero para conjunto de visitados da igual)
                """
                for v in self.adj_list.get(u, []):
                    if v not in visitados:
                        stack.append(v)
        return visitados

    def encontrar_puntos_articulacion(self):
        """
        Encuentra puntos de articulación (nodos cuya remoción aumenta el número de componentes conexas).
        Estos son los 'influencers puente' críticos.
        Algoritmo de Tarjan/Hopcroft (DFS based). O(V+E).
        Retorna: lista de nodos que son puntos de articulación.
        """
        visited = set()
        discovery = {}
        low = {}
        parent = {}
        ap = set()
        self.time = 0

        def dfs_ap(u):
            children = 0
            visited.add(u)
            discovery[u] = self.time
            low[u] = self.time
            self.time += 1

            for v in self.adj_list.get(u, []):
                if v == parent.get(u):
                    continue
                
                if v in visited:
                    low[u] = min(low[u], discovery[v])
                else:
                    parent[v] = u
                    children += 1
                    dfs_ap(v)
                    low[u] = min(low[u], low[v])

                    if parent.get(u) is not None and low[v] >= discovery[u]:
                        ap.add(u)
            
            if parent.get(u) is None and children > 1:
                ap.add(u)

        # Ejecutar DFS para cada componente no visitada
        for i in self.adj_list:
            if i not in visited:
                parent[i] = None
                dfs_ap(i)
        
        return list(ap)

    def crear_subgrafo_sin_nodos(self, nodos_a_eliminar):
        """
        Crea y retorna una nueva instancia de Grafo excluyendo los nodos especificados
        y sus aristas incidentes.
        """
        nuevo_grafo = Grafo()
        nodos_eliminar_set = set(nodos_a_eliminar)
        
        # Copiar nodos y aristas que no estén en el set de eliminación
        for u in self.adj_list:
            if u not in nodos_eliminar_set:
                # Asegurar que el nodo exista en el nuevo grafo aunque no tenga aristas
                if u not in nuevo_grafo.adj_list:
                    nuevo_grafo.adj_list[u] = []
                    nuevo_grafo.num_nodos += 1
                
                for v in self.adj_list[u]:
                    if v not in nodos_eliminar_set:
                        if u < v: # Solo agregar una vez por par
                            nuevo_grafo.agregar_arista(u, v)
        
        return nuevo_grafo

    def __str__(self):
        return f"Grafo(Nodos={self.num_nodos}, Aristas={self.num_aristas})"

if __name__ == "__main__":
    # Prueba rápida
    g = Grafo()
    # Crear un archivo dummy para probar
    dummy_path = "test_graph.txt"
    with open(dummy_path, "w") as f:
        f.write("0 1\n1 2\n2 3\n3 0\n0 2")
    
    g.cargar_desde_archivo(dummy_path)
    print(g)
    print("Vecinos de 0:", g.obtener_vecinos(0))
    
    # Limpieza
    if os.path.exists(dummy_path):
        os.remove(dummy_path)
