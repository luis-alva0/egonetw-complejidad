import os
import threading
import random
from tkinter import filedialog, messagebox
from view.path_window import PathSimulationWindow

class MainController:
    def __init__(self, model):
        self.model = model
        self.view = None
        self.influencers = []

    def set_view(self, view):
        self.view = view

    def load_dataset(self):
        file_path = filedialog.askopenfilename(
            title="Seleccionar Dataset",
            filetypes=[("Archivos Gzip", "*.gz"), ("Archivos de Texto", "*.txt"), ("Todos", "*.*")]
        )
        
        if file_path:
            self.view.log(f"Cargando dataset: {file_path}...")
            threading.Thread(target=self._load_dataset_thread, args=(file_path,), daemon=True).start()

    def _load_dataset_thread(self, file_path):
        try:
            self.model.cargar_desde_archivo(file_path)
            msg = f"--- 1. Carga de Dataset ---\nNodos: {self.model.num_nodos}\nAristas: {self.model.num_aristas}"
            self.view.after(0, lambda: self.view.log(msg))
            
            self.view.after(0, lambda: self.view.draw_original(self.model.adj_list))
            
            self._run_initial_analysis()
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error al cargar: {e}"))
            self.view.after(0, lambda: messagebox.showerror("Error", str(e)))

    def _run_initial_analysis(self):
        start_node = list(self.model.adj_list.keys())[0]
        dists = self.model.bfs(start_node)
        msg_bfs = f"\n[Automático] BFS desde nodo {start_node}: {len(dists)} nodos alcanzables."
        self.view.after(0, lambda: self.view.log(msg_bfs))
        
        comps = self.model.obtener_componentes_conexas()
        msg_uf = f"\n[Automático] Union-Find: {len(comps)} componentes conexas."
        msg_uf += f"\nTamaños (top 5): {[len(c) for c in sorted(comps, key=len, reverse=True)[:5]]}"
        self.view.after(0, lambda: self.view.log(msg_uf))

    def detect_influencers(self):
        if self.model.num_nodos == 0:
            messagebox.showwarning("Advertencia", "Primero cargue un dataset.")
            return
        
        self.view.log("\n--- 2. Detectando Influencers Puente ---")
        threading.Thread(target=self._detect_influencers_thread, daemon=True).start()

    def _detect_influencers_thread(self):
        try:
            aps = self.model.encontrar_puntos_articulacion()
            self.influencers = aps
            
            msg = f"Influencers encontrados: {len(aps)}\nIDs: {aps[:20]}..."
            self.view.after(0, lambda: self.view.log(msg))
            
            self.view.after(0, lambda: self.view.draw_influencers(self.model.adj_list, aps))
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error: {e}"))

    def run_simulation_only(self):
        if self.model.num_nodos == 0:
            messagebox.showwarning("Advertencia", "Primero cargue un dataset.")
            return
            
        self.view.log("\n--- 3. Simulando Ataque (Eliminando Influencers) ---")
        threading.Thread(target=self._simulation_only_thread, daemon=True).start()

    def _simulation_only_thread(self):
        try:
            if not self.influencers:
                self.view.after(0, lambda: self.view.log("[Info] No se han detectado influencers aún. Ejecutando detección automática..."))
                self.influencers = self.model.encontrar_puntos_articulacion()
                self.view.after(0, lambda: self.view.log(f"[Auto] Influencers encontrados: {len(self.influencers)}"))
            
            nodes_to_remove = self.influencers
            self.view.after(0, lambda: self.view.log(f"Eliminando {len(nodes_to_remove)} nodos clave..."))
            
            subgrafo = self.model.crear_subgrafo_sin_nodos(nodes_to_remove)
            comps = subgrafo.obtener_componentes_conexas()
            
            msg_sim = f"Simulación completada.\n"
            msg_sim += f"Nodos restantes: {subgrafo.num_nodos}\n"
            msg_sim += f"Componentes resultantes: {len(comps)}\n"
            msg_sim += f"Tamaños (top 5): {[len(c) for c in sorted(comps, key=len, reverse=True)[:5]]}"
            self.view.after(0, lambda: self.view.log(msg_sim))
            
            self.view.after(0, lambda: self.view.draw_fragmented(subgrafo.adj_list, comps))
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error: {e}"))

    def generate_random_nodes_for_paths(self):
        if self.model.num_nodos == 0:
            messagebox.showwarning("Advertencia", "Primero cargue un dataset.")
            return
            
        threading.Thread(target=self._generate_nodes_thread, daemon=True).start()

    def _generate_nodes_thread(self):
        try:
            all_nodes = list(self.model.adj_list.keys())
            sample_size = min(50, len(all_nodes))
            selected_nodes = random.sample(all_nodes, sample_size)
            self.random_sample = selected_nodes # Guardar para la ventana de simulación
            
            self.view.after(0, lambda: self.view.log(f"\n--- 4. Análisis de Caminos ---"))
            self.view.after(0, lambda: self.view.log(f"Generados {sample_size} nodos aleatorios."))
            
            start_node = 0
            if start_node not in self.model.adj_list:
                start_node = all_nodes[0]
            
            dists = self.model.bfs(start_node)
            
            valid_dists = []
            for node in selected_nodes:
                if node in dists:
                    valid_dists.append(dists[node])
            
            if valid_dists:
                avg_dist = sum(valid_dists) / len(valid_dists)
                min_dist = min(valid_dists)
                max_dist = max(valid_dists)
                unreachable = sample_size - len(valid_dists)
                
                stats_text = (
                    f"Muestra: {sample_size} nodos\n"
                    f"Referencia: Nodo {start_node}\n"
                    f"Distancia Promedio: {avg_dist:.2f}\n"
                    f"Distancia Mínima: {min_dist}\n"
                    f"Distancia Máxima: {max_dist}\n"
                    f"Inalcanzables: {unreachable}"
                )
            else:
                stats_text = "Ningún nodo de la muestra es alcanzable desde el nodo referencia."
            
            self.view.after(0, lambda: self.view.lbl_stats.config(text=stats_text))
            self.view.after(0, lambda: self.view.btn_open_sim.config(state='normal'))
            self.view.after(0, lambda: self.view.log(f"Estadísticas calculadas.\n{stats_text}"))
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error en análisis: {e}"))

    def open_path_simulation_window(self):
        # Obtener la muestra actual de nodos aleatorios
        # (Deberíamos guardarla en self.random_sample cuando se genera)
        if not hasattr(self, 'random_sample') or not self.random_sample:
            messagebox.showwarning("Advertencia", "Primero genere los nodos aleatorios.")
            return
            
        PathSimulationWindow(self.view, self, self.random_sample)

    def calculate_simulation_paths(self, u, v, window):
        threading.Thread(target=self._calculate_simulation_paths_thread, args=(u, v, window), daemon=True).start()

    def _calculate_simulation_paths_thread(self, u, v, window):
        try:
            window.window.after(0, lambda: window.log(f"--- Calculando camino de {u} a {v} ---"))
            
            # 1. Camino en Grafo Original
            path_orig = self.model.obtener_camino_mas_corto(u, v)
            if path_orig:
                msg_orig = f"[Original] Camino encontrado: {len(path_orig)-1} saltos."
                window.window.after(0, lambda: window.draw_graph(window.ax1, window.canvas1, self.model.adj_list, path_orig, "Grafo Original"))
            else:
                msg_orig = "[Original] No hay camino (Inalcanzable)."
                window.window.after(0, lambda: window.draw_graph(window.ax1, window.canvas1, self.model.adj_list, None, "Grafo Original"))
            
            window.window.after(0, lambda: window.log(msg_orig))
            
            # 2. Camino en Grafo Fragmentado
            # Necesitamos recrear el subgrafo sin influencers (o guardarlo en self)
            # Para asegurar consistencia, lo recreamos con los influencers actuales
            if not self.influencers:
                 self.influencers = self.model.encontrar_puntos_articulacion()
            
            subgrafo = self.model.crear_subgrafo_sin_nodos(self.influencers)
            path_frag = subgrafo.obtener_camino_mas_corto(u, v)
            
            if path_frag:
                msg_frag = f"[Fragmentado] Camino encontrado: {len(path_frag)-1} saltos."
                window.window.after(0, lambda: window.draw_graph(window.ax2, window.canvas2, subgrafo.adj_list, path_frag, "Grafo Fragmentado"))
            else:
                msg_frag = "[Fragmentado] CAMINO ROTO (Inalcanzable)."
                window.window.after(0, lambda: window.draw_graph(window.ax2, window.canvas2, subgrafo.adj_list, None, "Grafo Fragmentado"))
            
            window.window.after(0, lambda: window.log(msg_frag))
            
            # Comparación
            if path_orig and not path_frag:
                window.window.after(0, lambda: window.log(">> IMPACTO CRÍTICO: La eliminación de influencers cortó la comunicación."))
            elif path_orig and path_frag:
                diff = len(path_frag) - len(path_orig)
                if diff > 0:
                    window.window.after(0, lambda: window.log(f">> IMPACTO: El camino se hizo más largo en {diff} saltos."))
                else:
                    window.window.after(0, lambda: window.log(">> IMPACTO: Sin cambios en la longitud del camino."))
                    
        except Exception as e:
            window.window.after(0, lambda: window.log(f"Error: {e}"))
