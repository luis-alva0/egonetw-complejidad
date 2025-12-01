import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx

class MainWindow(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("Análisis de Red Social - Facebook Ego-Networks")
        self.geometry("1000x800")
        
        self._create_widgets()
        
    def _create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Panel de Control (Izquierda)
        control_panel = ttk.LabelFrame(main_frame, text="Controles", width=250)
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        # Botón Cargar Dataset
        self.btn_load = ttk.Button(control_panel, text="1. Cargar Dataset", command=self.controller.load_dataset)
        self.btn_load.pack(fill=tk.X, padx=5, pady=10)
        
        # Botón Detectar Influencers
        self.btn_influencers = ttk.Button(control_panel, text="2. Detectar Influencers", command=self.controller.detect_influencers)
        self.btn_influencers.pack(fill=tk.X, padx=5, pady=10)
        
        # Botón Simulación
        self.btn_sim = ttk.Button(control_panel, text="3. Simular Ataque (Eliminar Influencers)", command=self.controller.run_simulation_only)
        self.btn_sim.pack(fill=tk.X, padx=5, pady=10)
        
        # Botón Caminos (Futuro)
        self.btn_paths = ttk.Button(control_panel, text="4. Calcular Caminos (Futuro)", state='disabled')
        self.btn_paths.pack(fill=tk.X, padx=5, pady=10)
        
        # Log Area
        ttk.Label(control_panel, text="Log / Resultados:").pack(anchor=tk.W, padx=5, pady=(20, 0))
        self.log_area = scrolledtext.ScrolledText(control_panel, width=30, height=30, state='disabled')
        self.log_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Área de Visualización (Derecha) - Grid 2x2
        viz_panel = ttk.LabelFrame(main_frame, text="Visualización")
        viz_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configurar grid en viz_panel
        viz_panel.columnconfigure(0, weight=1)
        viz_panel.columnconfigure(1, weight=1)
        viz_panel.rowconfigure(0, weight=1)
        viz_panel.rowconfigure(1, weight=1)
        
        # Canvas 1: Grafo Original (Arriba Izq)
        self.frame_c1 = ttk.LabelFrame(viz_panel, text="1. Grafo Original")
        self.frame_c1.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.fig1 = plt.Figure(figsize=(3, 3), dpi=100)
        self.ax1 = self.fig1.add_subplot(111)
        self.ax1.axis('off')
        self.canvas1 = FigureCanvasTkAgg(self.fig1, self.frame_c1)
        self.canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Canvas 2: Influencers (Arriba Der)
        self.frame_c2 = ttk.LabelFrame(viz_panel, text="2. Influencers Puente")
        self.frame_c2.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)
        self.fig2 = plt.Figure(figsize=(3, 3), dpi=100)
        self.ax2 = self.fig2.add_subplot(111)
        self.ax2.axis('off')
        self.canvas2 = FigureCanvasTkAgg(self.fig2, self.frame_c2)
        self.canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Canvas 3: Fragmentado (Abajo Izq)
        self.frame_c3 = ttk.LabelFrame(viz_panel, text="3. Grafo Fragmentado (Simulación)")
        self.frame_c3.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)
        self.fig3 = plt.Figure(figsize=(3, 3), dpi=100)
        self.ax3 = self.fig3.add_subplot(111)
        self.ax3.axis('off')
        self.canvas3 = FigureCanvasTkAgg(self.fig3, self.frame_c3)
        self.canvas3.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Canvas 4: Análisis de Caminos (Abajo Der) - UI de Control
        self.frame_c4 = ttk.LabelFrame(viz_panel, text="4. Análisis de Caminos")
        self.frame_c4.grid(row=1, column=1, sticky="nsew", padx=2, pady=2)
        
        # Contenedor interno para centrar elementos
        self.c4_content = ttk.Frame(self.frame_c4)
        self.c4_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Botón Generar Nodos
        self.btn_gen_nodes = ttk.Button(self.c4_content, text="Generar Nodos Aleatorios", command=self.controller.generate_random_nodes_for_paths)
        self.btn_gen_nodes.pack(fill=tk.X, pady=5)
        
        # Área de Estadísticas
        self.stats_frame = ttk.LabelFrame(self.c4_content, text="Estadísticas de la Muestra")
        self.stats_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.lbl_stats = ttk.Label(self.stats_frame, text="Haga clic en 'Generar Nodos' para comenzar.", justify=tk.LEFT, wraplength=200)
        self.lbl_stats.pack(anchor=tk.NW, padx=5, pady=5)
        
        # Botón Abrir Ventana de Simulación
        self.btn_open_sim = ttk.Button(self.c4_content, text="Abrir Simulación de Caminos", command=self.controller.open_path_simulation_window, state='disabled')
        self.btn_open_sim.pack(fill=tk.X, pady=5)

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')
        
    # Métodos de dibujo específicos para cada canvas
    def draw_original(self, adj_list):
        self._draw_generic(self.ax1, self.canvas1, adj_list, None, 'lightblue')

    def draw_influencers(self, adj_list, influencers):
        self._draw_generic(self.ax2, self.canvas2, adj_list, influencers, 'lightblue', highlight_color='purple')

    def draw_paths_selection(self, adj_list, selected_nodes):
        self._draw_generic(self.ax3, self.canvas3, adj_list, selected_nodes, 'lightblue', highlight_color='red')

    def draw_fragmented(self, adj_list, components):
        self.log("Generando grafo fragmentado (1000 nodos)...")
        self.update_idletasks()
        
        self.ax3.clear()
        self.ax3.axis('off')
        
        G = nx.Graph()
        limit = 500
        
        # Estrategia de Muestreo Inteligente:
        # Queremos ver la fragmentación, así que priorizamos mostrar los componentes pequeños.
        # 1. Ordenar componentes por tamaño
        sorted_comps = sorted(components, key=len, reverse=True)
        largest_comp = set(sorted_comps[0]) if sorted_comps else set()
        
        nodes_to_draw = set()
        
        # 2. Agregar TODOS los nodos de los componentes pequeños (hasta cierto límite)
        # Saltamos el componente gigante (índice 0) al principio
        for comp in sorted_comps[1:]:
            for node in comp:
                if len(nodes_to_draw) < limit * 0.8: # Reservar 80% para fragmentos
                    nodes_to_draw.add(node)
                else:
                    break
            if len(nodes_to_draw) >= limit * 0.8:
                break
                
        # 3. Rellenar el resto con nodos del componente gigante (usando BFS para mantener coherencia visual)
        remaining_slots = limit - len(nodes_to_draw)
        if remaining_slots > 0 and largest_comp:
            # BFS para encontrar un subgrafo conectado dentro del componente gigante
            start_node = next(iter(largest_comp))
            queue = [start_node]
            visited_bfs = {start_node}
            
            while queue and remaining_slots > 0:
                u = queue.pop(0)
                if u not in nodes_to_draw:
                    nodes_to_draw.add(u)
                    remaining_slots -= 1
                
                if u in adj_list:
                    for v in adj_list[u]:
                        if v in largest_comp and v not in visited_bfs:
                            visited_bfs.add(v)
                            queue.append(v)
        
        # Construir el subgrafo visual
        for u in nodes_to_draw:
            if u in adj_list:
                for v in adj_list[u]:
                    if v in nodes_to_draw:
                        G.add_edge(u, v)
        
        pos = nx.spring_layout(G, seed=42, k=0.15) # k ajusta la repulsión
        
        # Colorear
        # Componente gigante -> Gris (Fondo)
        # Otros -> Colores vivos
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'cyan', 'magenta', 'yellow']
        node_colors = []
        
        for node in G.nodes():
            if node in largest_comp:
                node_colors.append('lightgray')
            else:
                # Buscar a qué componente pertenece (que no sea el gigante)
                color = 'black' # Fallback
                for i, comp in enumerate(sorted_comps[1:]):
                    if node in comp:
                        color = colors[i % len(colors)]
                        break
                node_colors.append(color)
        
        # Dibujar
        nx.draw_networkx_nodes(G, pos, ax=self.ax3, node_size=30, node_color=node_colors)
        nx.draw_networkx_edges(G, pos, ax=self.ax3, alpha=0.3)
        self.canvas3.draw()
        self.log("Grafo fragmentado generado.")

    def _draw_generic(self, ax, canvas, adj_list, highlight_nodes, base_color, highlight_color='red'):
        self.log("Generando visualización (1000 nodos)...")
        self.update_idletasks()
        
        ax.clear()
        ax.axis('off')
        
        G = nx.Graph()
        limit = 500
        count = 0
        
        nodes_to_draw = set()
        if highlight_nodes:
            nodes_to_draw.update(highlight_nodes)
            # Agregar vecinos para contexto
            for u in highlight_nodes:
                if u in adj_list:
                    for v in adj_list[u]:
                        if len(nodes_to_draw) < limit:
                            nodes_to_draw.add(v)
        else:
            for u in adj_list:
                nodes_to_draw.add(u)
                count += 1
                if count >= limit:
                    break
        
        for u in nodes_to_draw:
            if u in adj_list:
                for v in adj_list[u]:
                    if v in nodes_to_draw:
                        G.add_edge(u, v)
        
        pos = nx.spring_layout(G, seed=42)
        
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=20, node_color=base_color)
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.3)
        
        if highlight_nodes:
            valid_highlights = [n for n in highlight_nodes if n in G.nodes]
            nx.draw_networkx_nodes(G, pos, ax=ax, nodelist=valid_highlights, node_size=50, node_color=highlight_color)
            
        canvas.draw()
        self.log("Visualización generada.")
