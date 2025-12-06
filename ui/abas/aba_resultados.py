from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QTableWidget, QTableWidgetItem, QLabel, QGroupBox,
                             QScrollArea, QTextEdit, QFrame, QSplitter)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont
from core.visualizacoes import Visualizacoes
import pandas as pd

class AbaResultados(QWidget):
    def __init__(self):
        super().__init__()
        self.visualizacoes = Visualizacoes()
        self.df_male = None
        self.df_female = None
        
        # Dicionários para armazenar widgets de cada tab
        self.tab_widgets = {
            "masculino": {
                "container_graficos": None,
                "texto_interpretacoes": None,
                "texto_estatisticas": None
            },
            "feminino": {
                "container_graficos": None,
                "texto_interpretacoes": None,
                "texto_estatisticas": None
            }
        }
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Título
        titulo = QLabel("RESULTADOS DETALHADOS - ANÁLISE DE CLUSTERS")
        titulo.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titulo.setStyleSheet("color: #2c3e50; padding: 10px;")
        layout.addWidget(titulo)
        
        # Linha divisória
        linha = QFrame()
        linha.setFrameShape(QFrame.Shape.HLine)
        linha.setFrameShadow(QFrame.Shadow.Sunken)
        linha.setStyleSheet("background-color: #7f8c8d;")
        layout.addWidget(linha)
        
        # Abas para cada gênero
        self.tabs_resultados = QTabWidget()
        self.tabs_resultados.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                top: -1px;
                background-color: #ecf0f1;
            }
            QTabBar::tab {
                background-color: #95a5a6;
                color: white;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                background-color: #7f8c8d;
            }
        """)
        
        # Criar tabs
        self.criar_tab_masculino()
        self.criar_tab_feminino()
        
        # Adicionar tabs
        self.tabs_resultados.addTab(self.tab_masculino, "🚹 MASCULINO")
        self.tabs_resultados.addTab(self.tab_feminino, "🚺 FEMININO")
        
        layout.addWidget(self.tabs_resultados)
        self.setLayout(layout)
    
    def criar_tab_masculino(self):
        """Cria a tab para dados masculinos"""
        self.tab_masculino = QWidget()
        layout_tab = QVBoxLayout(self.tab_masculino)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        # Widget principal do scroll
        scroll_widget = QWidget()
        layout_scroll = QVBoxLayout(scroll_widget)
        
        # Divisor entre gráficos e interpretações
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Painel superior - Gráficos
        painel_graficos = QWidget()
        layout_graficos = QVBoxLayout(painel_graficos)
        
        grupo_graficos = QGroupBox("📊 GRÁFICOS DE ESPORTES POR CLUSTER")
        grupo_graficos.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_graficos = QVBoxLayout()
        
        # Container para gráficos (será populado dinamicamente)
        self.container_graficos_m = QVBoxLayout()
        layout_grupo_graficos.addLayout(self.container_graficos_m)
        
        grupo_graficos.setLayout(layout_grupo_graficos)
        layout_graficos.addWidget(grupo_graficos)
        
        # Painel inferior - Análises
        painel_analises = QWidget()
        layout_analises = QVBoxLayout(painel_analises)
        
        # Splitter horizontal para interpretações e estatísticas
        splitter_analises = QSplitter(Qt.Orientation.Horizontal)
        
        # Painel esquerdo - Interpretações
        painel_interpretacoes = QWidget()
        layout_interpretacoes = QVBoxLayout(painel_interpretacoes)
        
        grupo_interpretacoes = QGroupBox("📝 INTERPRETAÇÃO DOS CLUSTERS")
        grupo_interpretacoes.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2ecc71;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_interpretacoes = QVBoxLayout()
        
        self.texto_interpretacoes_m = QTextEdit()
        self.texto_interpretacoes_m.setReadOnly(True)
        self.texto_interpretacoes_m.setMinimumHeight(200)
        self.texto_interpretacoes_m.setStyleSheet("""
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 10px;
                font-family: 'Segoe UI', Arial, sans-serif;
                line-height: 1.5;
            }
        """)
        
        layout_grupo_interpretacoes.addWidget(self.texto_interpretacoes_m)
        grupo_interpretacoes.setLayout(layout_grupo_interpretacoes)
        layout_interpretacoes.addWidget(grupo_interpretacoes)
        
        # Painel direito - Estatísticas
        painel_estatisticas = QWidget()
        layout_estatisticas = QVBoxLayout(painel_estatisticas)
        
        grupo_estatisticas = QGroupBox("📈 ESTATÍSTICAS DETALHADAS")
        grupo_estatisticas.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e74c3c;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_estatisticas = QVBoxLayout()
        
        self.texto_estatisticas_m = QTextEdit()
        self.texto_estatisticas_m.setReadOnly(True)
        self.texto_estatisticas_m.setStyleSheet("""
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 10px;
                font-family: Consolas, 'Courier New', monospace;
            }
        """)
        
        layout_grupo_estatisticas.addWidget(self.texto_estatisticas_m)
        grupo_estatisticas.setLayout(layout_grupo_estatisticas)
        layout_estatisticas.addWidget(grupo_estatisticas)
        
        # Adicionar painéis ao splitter de análises
        splitter_analises.addWidget(painel_interpretacoes)
        splitter_analises.addWidget(painel_estatisticas)
        splitter_analises.setSizes([500, 500])
        
        layout_analises.addWidget(splitter_analises)
        
        # Adicionar painéis ao splitter principal
        splitter.addWidget(painel_graficos)
        splitter.addWidget(painel_analises)
        splitter.setSizes([600, 400])
        
        layout_scroll.addWidget(splitter)
        layout_scroll.addStretch()
        
        scroll.setWidget(scroll_widget)
        layout_tab.addWidget(scroll)
        
        # Armazenar referências
        self.tab_widgets["masculino"]["container_graficos"] = self.container_graficos_m
        self.tab_widgets["masculino"]["texto_interpretacoes"] = self.texto_interpretacoes_m
        self.tab_widgets["masculino"]["texto_estatisticas"] = self.texto_estatisticas_m
    
    def criar_tab_feminino(self):
        """Cria a tab para dados femininos"""
        self.tab_feminino = QWidget()
        layout_tab = QVBoxLayout(self.tab_feminino)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        # Widget principal do scroll
        scroll_widget = QWidget()
        layout_scroll = QVBoxLayout(scroll_widget)
        
        # Divisor entre gráficos e interpretações
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Painel superior - Gráficos
        painel_graficos = QWidget()
        layout_graficos = QVBoxLayout(painel_graficos)
        
        grupo_graficos = QGroupBox("📊 GRÁFICOS DE ESPORTES POR CLUSTER")
        grupo_graficos.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #9b59b6;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_graficos = QVBoxLayout()
        
        # Container para gráficos (será populado dinamicamente)
        self.container_graficos_f = QVBoxLayout()
        layout_grupo_graficos.addLayout(self.container_graficos_f)
        
        grupo_graficos.setLayout(layout_grupo_graficos)
        layout_graficos.addWidget(grupo_graficos)
        
        # Painel inferior - Análises
        painel_analises = QWidget()
        layout_analises = QVBoxLayout(painel_analises)
        
        # Splitter horizontal para interpretações e estatísticas
        splitter_analises = QSplitter(Qt.Orientation.Horizontal)
        
        # Painel esquerdo - Interpretações
        painel_interpretacoes = QWidget()
        layout_interpretacoes = QVBoxLayout(painel_interpretacoes)
        
        grupo_interpretacoes = QGroupBox("📝 INTERPRETAÇÃO DOS CLUSTERS")
        grupo_interpretacoes.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #f39c12;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_interpretacoes = QVBoxLayout()
        
        self.texto_interpretacoes_f = QTextEdit()
        self.texto_interpretacoes_f.setReadOnly(True)
        self.texto_interpretacoes_f.setMinimumHeight(200)
        self.texto_interpretacoes_f.setStyleSheet("""
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 10px;
                font-family: 'Segoe UI', Arial, sans-serif;
                line-height: 1.5;
            }
        """)
        
        layout_grupo_interpretacoes.addWidget(self.texto_interpretacoes_f)
        grupo_interpretacoes.setLayout(layout_grupo_interpretacoes)
        layout_interpretacoes.addWidget(grupo_interpretacoes)
        
        # Painel direito - Estatísticas
        painel_estatisticas = QWidget()
        layout_estatisticas = QVBoxLayout(painel_estatisticas)
        
        grupo_estatisticas = QGroupBox("📈 ESTATÍSTICAS DETALHADAS")
        grupo_estatisticas.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e74c3c;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_grupo_estatisticas = QVBoxLayout()
        
        self.texto_estatisticas_f = QTextEdit()
        self.texto_estatisticas_f.setReadOnly(True)
        self.texto_estatisticas_f.setStyleSheet("""
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 10px;
                font-family: Consolas, 'Courier New', monospace;
            }
        """)
        
        layout_grupo_estatisticas.addWidget(self.texto_estatisticas_f)
        grupo_estatisticas.setLayout(layout_grupo_estatisticas)
        layout_estatisticas.addWidget(grupo_estatisticas)
        
        # Adicionar painéis ao splitter de análises
        splitter_analises.addWidget(painel_interpretacoes)
        splitter_analises.addWidget(painel_estatisticas)
        splitter_analises.setSizes([500, 500])
        
        layout_analises.addWidget(splitter_analises)
        
        # Adicionar painéis ao splitter principal
        splitter.addWidget(painel_graficos)
        splitter.addWidget(painel_analises)
        splitter.setSizes([600, 400])
        
        layout_scroll.addWidget(splitter)
        layout_scroll.addStretch()
        
        scroll.setWidget(scroll_widget)
        layout_tab.addWidget(scroll)
        
        # Armazenar referências
        self.tab_widgets["feminino"]["container_graficos"] = self.container_graficos_f
        self.tab_widgets["feminino"]["texto_interpretacoes"] = self.texto_interpretacoes_f
        self.tab_widgets["feminino"]["texto_estatisticas"] = self.texto_estatisticas_f
    
    def atualizar_resultados(self, df_male, df_female, scaler_m, scaler_f, kmeans_m, kmeans_f):
        """Atualiza resultados com novos dados"""
        self.df_male = df_male
        self.df_female = df_female
        
        # Atualizar tab masculino
        if df_male is not None:
            self.atualizar_tab_genero(df_male, "masculino")
        
        # Atualizar tab feminino
        if df_female is not None:
            self.atualizar_tab_genero(df_female, "feminino")
    
    def atualizar_tab_genero(self, df_clustered, genero):
        """Atualiza uma tab específica com dados de um gênero"""
        try:
            container = self.tab_widgets[genero]["container_graficos"]
            texto_widget = self.tab_widgets[genero]["texto_interpretacoes"]
            estatisticas_widget = self.tab_widgets[genero]["texto_estatisticas"]
            
            # Limpar container de gráficos
            while container.count():
                item = container.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            genero_label = "Masculino" if genero == "masculino" else "Feminino"
            
            # Mensagem de carregamento
            loading_label = QLabel(f"🔄 Processando dados {genero_label.lower()}...")
            loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            loading_label.setStyleSheet("font-size: 14pt; color: #7f8c8d; padding: 20px;")
            container.addWidget(loading_label)
            
            # Atualizar interface imediatamente
            self.repaint()
            
            # Gerar gráficos
            graficos, tabela_esportes = self.visualizacoes.analisar_esportes_por_cluster(
                df_clustered, genero_label
            )
            
            # Remover mensagem de carregamento
            container.takeAt(0).widget().deleteLater()
            
            # Adicionar gráficos ao layout
            if graficos:
                for grafico in graficos:
                    label = QLabel()
                    label.setPixmap(grafico["pixmap"])
                    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    label.setStyleSheet("margin-bottom: 20px;")
                    container.addWidget(label)
                    
                    # Adicionar separador entre gráficos
                    if grafico != graficos[-1]:
                        separador = QFrame()
                        separador.setFrameShape(QFrame.Shape.HLine)
                        separador.setFrameShadow(QFrame.Shadow.Sunken)
                        separador.setStyleSheet("background-color: #bdc3c7; margin: 10px 0;")
                        container.addWidget(separador)
            else:
                erro_label = QLabel(f"❌ Não foi possível gerar gráficos para {genero_label}")
                erro_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                erro_label.setStyleSheet("color: #e74c3c; font-size: 12pt; padding: 20px;")
                container.addWidget(erro_label)
            
            # Gerar interpretações
            interpretacoes, resumo = self.visualizacoes.interpretar_clusters(
                df_clustered, genero_label
            )
            
            # Atualizar texto de interpretações
            if interpretacoes:
                texto_formatado = ""
                for interpretacao in interpretacoes:
                    texto_formatado += f"<div style='padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; border-radius: 3px;'>"
                    texto_formatado += interpretacao.replace('\n', '<br>')
                    texto_formatado += "</div><br>"
                
                texto_widget.setText(texto_formatado)
            else:
                texto_widget.setText(f"<div style='color: #e74c3c; padding: 20px; text-align: center;'>Nenhuma interpretação disponível para {genero_label}</div>")
            
            # Atualizar estatísticas
            estatisticas_texto = self.gerar_estatisticas_clusters(df_clustered, genero_label)
            estatisticas_widget.setText(estatisticas_texto)
            
            # Adicionar gráfico de distribuição
            pixmap_distribuicao = self.visualizacoes.criar_grafico_distribuicao_clusters(df_clustered, genero_label)
            if pixmap_distribuicao:
                label_distribuicao = QLabel()
                label_distribuicao.setPixmap(pixmap_distribuicao)
                label_distribuicao.setAlignment(Qt.AlignmentFlag.AlignCenter)
                label_distribuicao.setStyleSheet("margin-top: 20px;")
                container.addWidget(label_distribuicao)
            
        except Exception as e:
            print(f"Erro ao atualizar tab {genero}: {e}")
            texto_widget.setText(f"<div style='color: #e74c3c; padding: 20px;'>Erro ao processar dados {genero}: {str(e)}</div>")
    
    def gerar_estatisticas_clusters(self, df_clustered, genero_label):
        """Gera estatísticas detalhadas dos clusters"""
        try:
            if df_clustered is None or df_clustered.empty or 'Cluster' not in df_clustered.columns:
                return "Nenhum dado disponível para análise."
            
            estatisticas = "=" * 60 + "\n"
            estatisticas += f"ESTATÍSTICAS DETALHADAS - {genero_label.upper()}\n"
            estatisticas += "=" * 60 + "\n\n"
            
            # Estatísticas gerais
            total_atletas = len(df_clustered)
            estatisticas += "📊 ESTATÍSTICAS GERAIS:\n"
            estatisticas += "-" * 40 + "\n"
            estatisticas += f"• Total de atletas: {total_atletas:,}\n"
            estatisticas += f"• Número de clusters: {df_clustered['Cluster'].nunique()}\n\n"
            
            # Distribuição por cluster
            estatisticas += "📈 DISTRIBUIÇÃO POR CLUSTER:\n"
            estatisticas += "-" * 40 + "\n"
            distribuicao = df_clustered['Cluster'].value_counts().sort_index()
            
            for cluster, count in distribuicao.items():
                percentual = (count / total_atletas) * 100
                barra = "█" * int(percentual / 2)  # Barra de progresso simples
                estatisticas += f"  Cluster {cluster}: {count:6,} atletas ({percentual:5.1f}%) {barra}\n"
            
            estatisticas += "\n" + "=" * 60 + "\n\n"
            
            # Médias por cluster
            estatisticas += "📐 MÉDIAS POR CLUSTER:\n"
            estatisticas += "-" * 40 + "\n\n"
            
            colunas_numericas = ["Age", "Height", "Weight", "IMC"]
            colunas_disponiveis = [col for col in colunas_numericas if col in df_clustered.columns]
            
            if colunas_disponiveis:
                medias = df_clustered.groupby('Cluster')[colunas_disponiveis].mean()
                
                for cluster in sorted(medias.index):
                    linha = medias.loc[cluster]
                    estatisticas += f"🔷 CLUSTER {cluster}:\n"
                    
                    if 'Age' in colunas_disponiveis:
                        estatisticas += f"   • Idade média:      {linha['Age']:6.1f} anos\n"
                    if 'Height' in colunas_disponiveis:
                        estatisticas += f"   • Altura média:     {linha['Height']:6.1f} cm\n"
                    if 'Weight' in colunas_disponiveis:
                        estatisticas += f"   • Peso médio:       {linha['Weight']:6.1f} kg\n"
                    if 'IMC' in colunas_disponiveis:
                        estatisticas += f"   • IMC médio:        {linha['IMC']:6.1f}\n"
                    
                    estatisticas += "\n"
            
            # Valores máximos e mínimos
            estatisticas += "📏 VALORES EXTREMOS:\n"
            estatisticas += "-" * 40 + "\n"
            
            if 'Age' in colunas_disponiveis:
                estatisticas += f"• Idade:    Min = {df_clustered['Age'].min():.0f} anos, Max = {df_clustered['Age'].max():.0f} anos\n"
            if 'Height' in colunas_disponiveis:
                estatisticas += f"• Altura:   Min = {df_clustered['Height'].min():.0f} cm, Max = {df_clustered['Height'].max():.0f} cm\n"
            if 'Weight' in colunas_disponiveis:
                estatisticas += f"• Peso:     Min = {df_clustered['Weight'].min():.0f} kg, Max = {df_clustered['Weight'].max():.0f} kg\n"
            if 'IMC' in colunas_disponiveis:
                estatisticas += f"• IMC:      Min = {df_clustered['IMC'].min():.1f}, Max = {df_clustered['IMC'].max():.1f}\n"
            
            estatisticas += "\n" + "=" * 60 + "\n"
            
            return estatisticas
            
        except Exception as e:
            return f"Erro ao gerar estatísticas: {str(e)}"