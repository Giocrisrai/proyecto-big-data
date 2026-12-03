import sys
from pathlib import Path

# Los scripts del curso no son un paquete: se agregan al path para importarlos en las pruebas.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
