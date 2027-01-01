"""Solo las paginas con listas largas: una vuelta corta de ajustes.py."""
import os, runpy
os.environ["PAGINAS"] = "mando pantalla fecha teclado bateria impresoras"; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ajustes.py"), run_name="__main__")
