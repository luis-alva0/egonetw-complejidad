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
        self.btn_load = ttk.Button(control_panel, text="Cargar Dataset", command=self.controller.load_dataset)
        self.btn_load.pack(fill=tk.X, padx=5, pady=5)
        
        # Selección de Algoritmo
        ttk.Label(control_panel, text="Algoritmo:").pack(anchor=tk.W, padx=5, pady=(10, 0))
        self.combo_algo = ttk.Combobox(control_panel, values=[
            "Ejecutar BFS",
            "Detectar Comunidades (Union-Find)",
            "Calcular Caminos (Floyd-W)",
            "Detectar Influencers Puente"
        ], state="readonly")
        self.combo_algo.pack(fill=tk.X, padx=5, pady=5)
        self.combo_algo.current(0)
        
        # Botón Ejecutar
        self.btn_run = ttk.Button(control_panel, text="Ejecutar Algoritmo", command=self.controller.run_algorithm)
        self.btn_run.pack(fill=tk.X, padx=5, pady=5)
        
        # Log Area
        ttk.Label(control_panel, text="Log / Resultados:").pack(anchor=tk.W, padx=5, pady=(10, 0))
        self.log_area = scrolledtext.ScrolledText(control_panel, width=30, height=20, state='disabled')
        self.log_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Área de Visualización (Derecha) - Split en 2
        viz_panel = ttk.LabelFrame(main_frame, text="Visualización")
        viz_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Split container
        viz_split = ttk.PanedWindow(viz_panel, orient=tk.HORIZONTAL)
        viz_split.pack(fill=tk.BOTH, expand=True)
        
        # Canvas Original
        self.frame_orig = ttk.LabelFrame(viz_split, text="Grafo Original")
        viz_split.add(self.frame_orig, weight=1)
        
        self.figure_orig = plt.Figure(figsize=(4, 4), dpi=100)
        self.ax_orig = self.figure_orig.add_subplot(111)
        self.ax_orig.axis('off')
        self.canvas_orig = FigureCanvasTkAgg(self.figure_orig, self.frame_orig)
        self.canvas_orig.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Canvas Simulación
        self.frame_sim = ttk.LabelFrame(viz_split, text="Simulación: Grafo Fragmentado")
        viz_split.add(self.frame_sim, weight=1)
        
        self.figure_sim = plt.Figure(figsize=(4, 4), dpi=100)
        self.ax_sim = self.figure_sim.add_subplot(111)
        self.ax_sim.axis('off')
        self.canvas_sim = FigureCanvasTkAgg(self.figure_sim, self.frame_sim)
        self.canvas_sim.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Controles de Simulación (Abajo del panel izquierdo)
        sim_panel = ttk.LabelFrame(control_panel, text="Simulación de Ataque")
        sim_panel.pack(fill=tk.X, padx=5, pady=20)
        
        ttk.Label(sim_panel, text="Nodos a eliminar (IDs sep. por coma):").pack(anchor=tk.W, padx=5, pady=5)
        self.entry_remove = ttk.Entry(sim_panel)
        self.entry_remove.pack(fill=tk.X, padx=5, pady=5)
        
        self.btn_sim = ttk.Button(sim_panel, text="Simular Eliminación", command=self.controller.run_simulation)
        self.btn_sim.pack(fill=tk.X, padx=5, pady=5)

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')
        
    def get_selected_algorithm(self):
        return self.combo_algo.get()
        
    def get_nodes_to_remove(self):
        return self.entry_remove.get()

    def draw_graph(self, adj_list, highlight_nodes=None, title="Grafo"):
        self._draw_on_canvas(self.ax_orig, self.canvas_orig, adj_list, highlight_nodes, title)

    def draw_simulation_graph(self, adj_list, components=None, title="Grafo Fragmentado"):
        self.ax_sim.clear()
        self.ax_sim.axis('off')
        self.ax_sim.set_title(title)
        
        G = nx.Graph()
        limit = 200
        count = 0
        
        # Dibujar nodos (limitados)
        nodes_to_draw = set()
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
        
        if components:
            # Colorear por componentes
            # Generar mapa de colores
            colors = ['red', 'blue', 'green', 'orange', 'purple', 'cyan', 'magenta', 'yellow']
            node_colors = []
            for node in G.nodes():
                color = 'gray'
                for i, comp in enumerate(components):
                    if node in comp:
                        color = colors[i % len(colors)]
                        break
                node_colors.append(color)
            
            nx.draw_networkx_nodes(G, pos, ax=self.ax_sim, node_size=30, node_color=node_colors)
        else:
            nx.draw_networkx_nodes(G, pos, ax=self.ax_sim, node_size=20, node_color='lightgreen')
            
        nx.draw_networkx_edges(G, pos, ax=self.ax_sim, alpha=0.3)
        self.canvas_sim.draw()

    def _draw_on_canvas(self, ax, canvas, adj_list, highlight_nodes, title):
        ax.clear()
        ax.axis('off')
        ax.set_title(title)
        
        G = nx.Graph()
        limit = 200
        count = 0
        
        nodes_to_draw = set()
        if highlight_nodes:
            nodes_to_draw.update(highlight_nodes)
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
        
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=20, node_color='lightgreen')
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.3)
        
        if highlight_nodes:
            valid_highlights = [n for n in highlight_nodes if n in G.nodes]
            nx.draw_networkx_nodes(G, pos, ax=ax, nodelist=valid_highlights, node_size=50, node_color='purple')
            
        canvas.draw()
