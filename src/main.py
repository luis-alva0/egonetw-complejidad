import sys
import os

# Asegurar que src está en el path
sys.path.append(os.path.dirname(__file__))

import tkinter as tk
from model.model import Grafo
from view.main_window import MainWindow
from controller.main_controller import MainController

def main():
    # Instanciar Modelo
    grafo = Grafo()
    
    # Instanciar Controlador
    controller = MainController(grafo)
    
    # Instanciar Vista
    app = MainWindow(controller)
    
    # Conectar Vista al Controlador
    controller.set_view(app)
    
    # Iniciar Loop
    app.mainloop()

if __name__ == "__main__":
    main()
