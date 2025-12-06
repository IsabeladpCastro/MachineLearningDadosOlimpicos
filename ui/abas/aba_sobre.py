from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTextEdit, 
                             QGroupBox, QFrame, QPushButton, QHBoxLayout)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
import webbrowser

class AbaSobre(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Título
        titulo = QLabel("SISTEMA DE ANÁLISE DE ATLETAS COM K-MEANS")
        titulo.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titulo.setStyleSheet("color: #2c3e50; padding: 20px;")
        layout.addWidget(titulo)
        
        # Linha divisória
        linha = QFrame()
        linha.setFrameShape(QFrame.Shape.HLine)
        linha.setFrameShadow(QFrame.Shadow.Sunken)
        linha.setStyleSheet("background-color: #3498db; margin: 0 20px;")
        layout.addWidget(linha)
        
        # Grupo sobre
        grupo_sobre = QGroupBox("📚 SOBRE O PROJETO")
        grupo_sobre.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14pt;
                border: 3px solid #2c3e50;
                border-radius: 10px;
                margin: 20px;
                padding-top: 20px;
                background-color: #ecf0f1;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 10px 0 10px;
                color: #2c3e50;
            }
        """)
        
        layout_sobre = QVBoxLayout()
        
        # Descrição do projeto
        descricao = QTextEdit()
        descricao.setReadOnly(True)
        descricao.setHtml(self.get_descricao_html())
        descricao.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 15px;
                font-size: 11pt;
                line-height: 1.6;
            }
        """)
        descricao.setMaximumHeight(400)
        
        layout_sobre.addWidget(descricao)
        grupo_sobre.setLayout(layout_sobre)
        layout.addWidget(grupo_sobre)
        
        # Grupo de funcionalidades
        grupo_func = QGroupBox("⚡ FUNCIONALIDADES PRINCIPAIS")
        grupo_func.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 8px;
                margin: 20px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 10px 0 10px;
                color: #2980b9;
            }
        """)
        
        layout_func = QVBoxLayout()
        func_texto = QTextEdit()
        func_texto.setReadOnly(True)
        func_texto.setHtml(self.get_funcionalidades_html())
        func_texto.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                padding: 15px;
                font-size: 10.5pt;
            }
        """)
        func_texto.setMaximumHeight(250)
        
        layout_func.addWidget(func_texto)
        grupo_func.setLayout(layout_func)
        layout.addWidget(grupo_func)
        
        # Grupo de tecnologias
        grupo_tech = QGroupBox("🛠️ TECNOLOGIAS UTILIZADAS")
        grupo_tech.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2ecc71;
                border-radius: 8px;
                margin: 20px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 10px 0 10px;
                color: #27ae60;
            }
        """)
        
        layout_tech = QVBoxLayout()
        tech_texto = QTextEdit()
        tech_texto.setReadOnly(True)
        tech_texto.setHtml(self.get_tecnologias_html())
        tech_texto.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                padding: 15px;
                font-size: 10.5pt;
            }
        """)
        tech_texto.setMaximumHeight(200)
        
        layout_tech.addWidget(tech_texto)
        grupo_tech.setLayout(layout_tech)
        layout.addWidget(grupo_tech)
        
        # Botões de ação
        layout_botoes = QHBoxLayout()
        
        btn_github = QPushButton("🌐 Ver Código no GitHub")
        btn_github.setStyleSheet("""
            QPushButton {
                background-color: #2c3e50;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
        """)
        btn_github.clicked.connect(self.abrir_github)
        
        btn_docs = QPushButton("📖 Documentação")
        btn_docs.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_docs.clicked.connect(self.abrir_documentacao)
        
        layout_botoes.addStretch()
        layout_botoes.addWidget(btn_github)
        layout_botoes.addWidget(btn_docs)
        layout_botoes.addStretch()
        
        layout.addLayout(layout_botoes)
        
        # Créditos
        creditos = QLabel("© 2024 Sistema de Análise de Atletas - Desenvolvido com Python e PyQt6")
        creditos.setAlignment(Qt.AlignmentFlag.AlignCenter)
        creditos.setStyleSheet("color: #7f8c8d; font-style: italic; padding: 20px;")
        layout.addWidget(creditos)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def get_descricao_html(self):
        return """
        <div style="text-align: justify;">
        <p>Este sistema utiliza <b>algoritmos de Machine Learning</b> para analisar dados de atletas 
        olímpicos e identificar padrões em suas características físicas. O objetivo principal é 
        classificar atletas em grupos (clusters) com características similares e recomendar esportes 
        baseado nessas características.</p>
        
        <p>O projeto foi desenvolvido para demonstrar a aplicação prática de técnicas de 
        <b>aprendizado não supervisionado</b> (K-Means) e <b>redução de dimensionalidade</b> (PCA) 
        em dados esportivos reais.</p>
        
        <p><b>Dataset utilizado:</b> athlete_events.csv - Contém dados históricos de atletas olímpicos 
        desde 1896, incluindo informações como idade, altura, peso, esporte, país, e medalhas conquistadas.</p>
        </div>
        """
    
    def get_funcionalidades_html(self):
        return """
        <div style="line-height: 1.8;">
        <table style="width: 100%; border-collapse: collapse;">
        <tr>
            <td style="padding: 8px; vertical-align: top; width: 50%;">
                <span style="color: #e74c3c; font-weight: bold;">• 📊 Análise Exploratória</span><br>
                Visualização e pré-processamento de dados esportivos
            </td>
            <td style="padding: 8px; vertical-align: top; width: 50%;">
                <span style="color: #3498db; font-weight: bold;">• 🎯 Clustering Inteligente</span><br>
                Agrupamento de atletas por características físicas
            </td>
        </tr>
        <tr>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #2ecc71; font-weight: bold;">• 🏆 Sistema de Recomendação</span><br>
                Sugestão de esportes baseada em características
            </td>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #9b59b6; font-weight: bold;">• 📈 Visualizações Interativas</span><br>
                Gráficos PCA e análise por cluster
            </td>
        </tr>
        <tr>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #f39c12; font-weight: bold;">• 👥 Separação por Gênero</span><br>
                Análises independentes para homens e mulheres
            </td>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #1abc9c; font-weight: bold;">• 📋 Estatísticas Detalhadas</span><br>
                Métricas e interpretações dos clusters
            </td>
        </tr>
        </table>
        </div>
        """
    
    def get_tecnologias_html(self):
        return """
        <div style="line-height: 1.8;">
        <table style="width: 100%; border-collapse: collapse;">
        <tr>
            <td style="padding: 8px; vertical-align: top; width: 50%;">
                <span style="color: #e74c3c;">🔹 Python 3.8+</span><br>
                Linguagem principal do projeto
            </td>
            <td style="padding: 8px; vertical-align: top; width: 50%;">
                <span style="color: #41b883;">🔹 PyQt6</span><br>
                Interface gráfica moderna
            </td>
        </tr>
        <tr>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #f39c12;">🔹 scikit-learn</span><br>
                Machine Learning (K-Means, PCA)
            </td>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #150458;">🔹 pandas</span><br>
                Manipulação de dados
            </td>
        </tr>
        <tr>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #3498db;">🔹 matplotlib</span><br>
                Visualização de dados
            </td>
            <td style="padding: 8px; vertical-align: top;">
                <span style="color: #27ae60;">🔹 numpy</span><br>
                Computação numérica
            </td>
        </tr>
        </table>
        </div>
        """
    
    def abrir_github(self):
        webbrowser.open("https://github.com")
    
    def abrir_documentacao(self):
        webbrowser.open("https://scikit-learn.org")