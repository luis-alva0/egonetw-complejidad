import os
import threading
import random
from tkinter import filedialog, messagebox

class MainController:
    def __init__(self, model):
        self.model = model
        self.view = None # Se asignará después de crear la vista

    def set_view(self, view):
        self.view = view

    def load_dataset(self):
        file_path = filedialog.askopenfilename(
            title="Seleccionar Dataset",
            filetypes=[("Archivos Gzip", "*.gz"), ("Archivos de Texto", "*.txt"), ("Todos", "*.*")]
        )
        
        if file_path:
            self.view.log(f"Cargando dataset: {file_path}...")
            # Ejecutar en hilo separado para no congelar GUI
            threading.Thread(target=self._load_dataset_thread, args=(file_path,), daemon=True).start()

    def _load_dataset_thread(self, file_path):
        try:
            self.model.cargar_desde_archivo(file_path)
            msg = f"Carga Exitosa.\nNodos: {self.model.num_nodos}\nAristas: {self.model.num_aristas}"
            self.view.after(0, lambda: self.view.log(msg))
            self.view.after(0, lambda: self.view.draw_graph(self.model.adj_list, title="Grafo Completo (Muestra)"))
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error al cargar: {e}"))
            self.view.after(0, lambda: messagebox.showerror("Error", str(e)))

    def run_algorithm(self):
        if self.model.num_nodos == 0:
            messagebox.showwarning("Advertencia", "Primero cargue un dataset.")
            return

        algo = self.view.get_selected_algorithm()
        self.view.log(f"Ejecutando: {algo}...")
        
        threading.Thread(target=self._run_algorithm_thread, args=(algo,), daemon=True).start()

    def _run_algorithm_thread(self, algo):
        try:
            if algo == "Ejecutar BFS":
                # BFS desde el nodo 0 (o el primero disponible)
                start_node = list(self.model.adj_list.keys())[0]
                dists = self.model.bfs(start_node)
                
                # Mostrar resultados
                msg = f"BFS desde nodo {start_node} completado.\nNodos alcanzables: {len(dists)}"
                self.view.after(0, lambda: self.view.log(msg))
                # Visualizar coloreando nodos cercanos
                # (Opcional: lógica compleja de visualización)
                
            elif algo == "Detectar Comunidades (Union-Find)":
                comps = self.model.obtener_componentes_conexas()
                msg = f"Componentes Conexas encontradas: {len(comps)}\n"
                msg += f"Tamaños (top 5): {[len(c) for c in sorted(comps, key=len, reverse=True)[:5]]}"
                self.view.after(0, lambda: self.view.log(msg))
                
            elif algo == "Calcular Caminos (Floyd-W)":
                # Selección aleatoria de 50 nodos
                all_nodes = list(self.model.adj_list.keys())
                sample_size = min(50, len(all_nodes))
                nodes = random.sample(all_nodes, sample_size)
                
                msg_start = f"Ejecutando Floyd-Warshall en muestra aleatoria de {sample_size} nodos..."
                self.view.after(0, lambda: self.view.log(msg_start))
                self.view.after(0, lambda: self.view.log(f"Nodos seleccionados: {nodes}"))
                
                dist_matrix, _ = self.model.floyd_warshall(nodes)
                msg = "Floyd-Warshall completado.\nMatriz calculada para 50 nodos."
                self.view.after(0, lambda: self.view.log(msg))
                # Visualizar este subgrafo
                self.view.after(0, lambda: self.view.draw_graph(self.model.adj_list, highlight_nodes=nodes, title="Subgrafo Floyd-Warshall"))

            elif algo == "Detectar Influencers Puente":
                msg_start = "Buscando Puntos de Articulación (Influencers Puente)..."
                self.view.after(0, lambda: self.view.log(msg_start))
                
                aps = self.model.encontrar_puntos_articulacion()
                
                msg = f"Influencers Puente encontrados: {len(aps)}\n"
                msg += f"IDs (muestra): {aps[:20]}..." if len(aps) > 20 else f"IDs: {aps}"
                self.view.after(0, lambda: self.view.log(msg))
                
                # Visualizar: Dibujar grafo destacando los APs
                # Si son muchos, dibujamos un subgrafo alrededor de ellos
                self.view.after(0, lambda: self.view.draw_graph(self.model.adj_list, highlight_nodes=aps, title="Influencers Puente (Puntos de Articulación)"))

        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error en algoritmo: {e}"))

    def run_simulation(self):
        input_str = self.view.get_nodes_to_remove()
        if not input_str:
            messagebox.showwarning("Advertencia", "Ingrese IDs de nodos a eliminar.")
            return
        
        try:
            # Parsear input: "0, 107, 3980" -> [0, 107, 3980]
            nodes_to_remove = [int(x.strip()) for x in input_str.split(',') if x.strip()]
            
            self.view.log(f"Simulando eliminación de {len(nodes_to_remove)} nodos: {nodes_to_remove}...")
            
            threading.Thread(target=self._run_simulation_thread, args=(nodes_to_remove,), daemon=True).start()
            
        except ValueError:
            messagebox.showerror("Error", "Formato inválido. Use números separados por coma.")

    def _run_simulation_thread(self, nodes_to_remove):
        try:
            # Crear subgrafo
            subgrafo = self.model.crear_subgrafo_sin_nodos(nodes_to_remove)
            
            # Analizar conectividad
            comps = subgrafo.obtener_componentes_conexas()
            
            msg = f"Simulación completada.\n"
            msg += f"Nodos restantes: {subgrafo.num_nodos}\n"
            msg += f"Componentes resultantes: {len(comps)}\n"
            msg += f"Tamaños (top 5): {[len(c) for c in sorted(comps, key=len, reverse=True)[:5]]}"
            
            self.view.after(0, lambda: self.view.log(msg))
            
            # Visualizar en el segundo canvas
            self.view.after(0, lambda: self.view.draw_simulation_graph(subgrafo.adj_list, components=comps, title="Grafo Fragmentado"))
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error en simulación: {e}"))
