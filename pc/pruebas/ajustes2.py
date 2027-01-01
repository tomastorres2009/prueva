"""Otra parte de las paginas de Ajustes (ver ajustes.py)."""
import os; os.environ["PARTE"] = "2"
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ajustes.py")).read(), "ajustes.py", "exec"))
