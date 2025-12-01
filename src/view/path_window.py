import tkinter as tk
from tkinter import ttk, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx

class PathSimulationWindow:
    def __init__(self, parent, controller, nodes_sample):
        self.window = tk.Toplevel(parent)
        self.window.title("Simulación de Caminos")
        self.window.geometry("1000x600")
        self.controller = controller
        self.nodes_sample = sorted(nodes_sample)
        
        self._setup_ui()
        
    def _setup_ui(self):
        # Panel Superior: Controles
        control_frame = ttk.LabelFrame(self.window, text="Controles de Simulación")
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # Selección de Nodos
        ttk.Label(control_frame, text="Nodo Origen:").pack(side=tk.LEFT, padx=5)
        self.combo_start = ttk.Combobox(control_frame, values=self.nodes_sample, state="readonly", width=10)
        self.combo_start.pack(side=tk.LEFT, padx=5)
        if self.nodes_sample: self.combo_start.current(0)
        
        ttk.Label(control_frame, text="Nodo Destino:").pack(side=tk.LEFT, padx=5)
        self.combo_end = ttk.Combobox(control_frame, values=self.nodes_sample, state="readonly", width=10)
        self.combo_end.pack(side=tk.LEFT, padx=5)
        if len(self.nodes_sample) > 1: self.combo_end.current(1)
        
        # Botón Calcular
        self.btn_calc = ttk.Button(control_frame, text="Calcular Caminos", command=self._on_calculate)
        self.btn_calc.pack(side=tk.LEFT, padx=20)
        
        # Panel Central: Visualización (2 columnas)
        viz_frame = ttk.Frame(self.window)
        viz_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Columna Izquierda: Grafo Original
        frame_left = ttk.LabelFrame(viz_frame, text="Grafo Original")
        frame_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.fig1 = plt.Figure(figsize=(4, 4), dpi=100)
        self.ax1 = self.fig1.add_subplot(111)
        self.ax1.axis('off')
        self.canvas1 = FigureCanvasTkAgg(self.fig1, frame_left)
        self.canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Columna Derecha: Grafo Fragmentado
        frame_right = ttk.LabelFrame(viz_frame, text="Grafo Fragmentado (Sin Influencers)")
        frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        self.fig2 = plt.Figure(figsize=(4, 4), dpi=100)
        self.ax2 = self.fig2.add_subplot(111)
        self.ax2.axis('off')
        self.canvas2 = FigureCanvasTkAgg(self.fig2, frame_right)
        self.canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Panel Inferior: Log
        log_frame = ttk.LabelFrame(self.window, text="Resultados del Análisis")
        log_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        self.log_area = scrolledtext.ScrolledText(log_frame, height=8, state='disabled')
        self.log_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _on_calculate(self):
        start = self.combo_start.get()
        end = self.combo_end.get()
        
        if not start or not end:
            return
            
        try:
            u = int(start)
            v = int(end)
            self.controller.calculate_simulation_paths(u, v, self)
        except ValueError:
            pass

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def draw_graph(self, ax, canvas, adj_list, path=None, title=""):
        ax.clear()
        ax.axis('off')
        ax.set_title(title)
        
        if not adj_list:
            canvas.draw()
            return

        # Crear grafo NetworkX para dibujar
        G = nx.Graph()
        
        # Estrategia: Dibujar el camino y sus vecinos inmediatos para contexto
        nodes_to_draw = set()
        if path:
            nodes_to_draw.update(path)
            for node in path:
                if node in adj_list:
                    # Agregar algunos vecinos para contexto (max 5 por nodo)
                    vecinos = adj_list[node][:5]
                    nodes_to_draw.update(vecinos)
        else:
            # Si no hay camino, dibujar los nodos start/end y sus vecinos
            try:
                start = int(self.combo_start.get())
                end = int(self.combo_end.get())
                nodes_to_draw.add(start)
                nodes_to_draw.add(end)
                if start in adj_list: nodes_to_draw.update(adj_list[start][:10])
                if end in adj_list: nodes_to_draw.update(adj_list[end][:10])
            except:
                pass

        # Construir aristas
        for u in nodes_to_draw:
            if u in adj_list:
                for v in adj_list[u]:
                    if v in nodes_to_draw:
                        G.add_edge(u, v)
        
        if not G.nodes():
            canvas.draw()
            return

        pos = nx.spring_layout(G, seed=42)
        
        # Colores
        node_colors = []
        for node in G.nodes():
            if path and node in path:
                if node == path[0] or node == path[-1]:
                    node_colors.append('green') # Inicio/Fin
                else:
                    node_colors.append('red') # Camino
            else:
                node_colors.append('lightgray') # Contexto
        
        # Dibujar
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=100, node_color=node_colors)
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.3)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8)
        
        # Resaltar aristas del camino
        if path and len(path) > 1:
            path_edges = list(zip(path, path[1:]))
            valid_path_edges = [(u, v) for u, v in path_edges if G.has_edge(u, v)]
            nx.draw_networkx_edges(G, pos, ax=ax, edgelist=valid_path_edges, edge_color='red', width=2)
            
        canvas.draw()
