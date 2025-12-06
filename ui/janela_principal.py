import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget, QVBoxLayout, QWidget
from ui.abas.aba_dashboard import AbaDashboard
from ui.abas.aba_resultados import AbaResultados
from ui.abas.aba_sobre import AbaSobre

class JanelaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Análise de Atletas - K-Means")
        self.setGeometry(100, 100, 1200, 800)
        
        # Criar widget central e layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Criar abas
        self.tabs = QTabWidget()
        
        # Instanciar abas
        self.aba_dashboard = AbaDashboard()
        self.aba_resultados = AbaResultados()
        self.aba_sobre = AbaSobre()
        
        # Adicionar abas
        self.tabs.addTab(self.aba_dashboard, "Dashboard")
        self.tabs.addTab(self.aba_resultados, "Resultados")
        self.tabs.addTab(self.aba_sobre, "Sobre")
        
        layout.addWidget(self.tabs)
        
        # Conectar sinais
        self.aba_dashboard.dados_processados.connect(self.aba_resultados.atualizar_resultados)

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    janela = JanelaPrincipal()
    janela.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()