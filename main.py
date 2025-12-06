import sys
from PyQt6.QtWidgets import QApplication
from ui.janela_principal import JanelaPrincipal

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    janela = JanelaPrincipal()
    janela.show()
    
    sys.exit(app.exec())