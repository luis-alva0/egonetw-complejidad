import os
import threading
import random
from tkinter import filedialog, messagebox

class MainController:
    def __init__(self, model):
        self.model = model
        self.view = None # Se asignará después de crear la vista
        self.influencers = [] # Almacenar influencers detectados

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
            msg = f"--- 1. Carga de Dataset ---\nNodos: {self.model.num_nodos}\nAristas: {self.model.num_aristas}"
            self.view.after(0, lambda: self.view.log(msg))
            
            # Dibujar Grafo Original (Canvas 1)
            self.view.after(0, lambda: self.view.draw_original(self.model.adj_list))
            
            # Ejecutar BFS y Union-Find automáticamente
            self._run_initial_analysis()
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error al cargar: {e}"))
            self.view.after(0, lambda: messagebox.showerror("Error", str(e)))

    def _run_initial_analysis(self):
        # BFS
        start_node = list(self.model.adj_list.keys())[0]
        dists = self.model.bfs(start_node)
        msg_bfs = f"\n[Automático] BFS desde nodo {start_node}: {len(dists)} nodos alcanzables."
        self.view.after(0, lambda: self.view.log(msg_bfs))
        
        # Union-Find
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
            self.influencers = aps # Guardar para uso posterior
            
            msg = f"Influencers encontrados: {len(aps)}\nIDs: {aps[:20]}..."
            self.view.after(0, lambda: self.view.log(msg))
            
            # Dibujar en Canvas 2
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
            # Verificar si tenemos influencers
            if not self.influencers:
                self.view.after(0, lambda: self.view.log("[Info] No se han detectado influencers aún. Ejecutando detección automática..."))
                self.influencers = self.model.encontrar_puntos_articulacion()
                self.view.after(0, lambda: self.view.log(f"[Auto] Influencers encontrados: {len(self.influencers)}"))
            
            nodes_to_remove = self.influencers
            self.view.after(0, lambda: self.view.log(f"Eliminando {len(nodes_to_remove)} nodos clave..."))
            
            # Crear subgrafo
            subgrafo = self.model.crear_subgrafo_sin_nodos(nodes_to_remove)
            comps = subgrafo.obtener_componentes_conexas()
            
            msg_sim = f"Simulación completada.\n"
            msg_sim += f"Nodos restantes: {subgrafo.num_nodos}\n"
            msg_sim += f"Componentes resultantes: {len(comps)}\n"
            msg_sim += f"Tamaños (top 5): {[len(c) for c in sorted(comps, key=len, reverse=True)[:5]]}"
            self.view.after(0, lambda: self.view.log(msg_sim))
            
            # Dibujar en Canvas 3 (Ahora es el de Fragmentado)
            # Nota: En la vista, draw_fragmented usa self.ax4/canvas4. Debemos actualizar la vista también si cambiamos el canvas target.
            # OJO: En el paso anterior actualizamos main_window para que Canvas 3 sea "Grafo Fragmentado".
            # Pero el método draw_fragmented en main_window.py (que no edité en el paso anterior) probablemente sigue apuntando a ax4.
            # Debo verificar main_window.py draw_fragmented.
            
            # Asumiendo que main_window.py necesita actualización en sus métodos draw,
            # voy a llamar a draw_fragmented y luego corregiré main_window si es necesario.
            self.view.after(0, lambda: self.view.draw_fragmented(subgrafo.adj_list, comps))
            
        except Exception as e:
            self.view.after(0, lambda: self.view.log(f"Error: {e}"))
