from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QGroupBox, QFormLayout, QLineEdit, 
                             QComboBox, QTextEdit, QSplitter, QMessageBox, 
                             QScrollArea, QProgressBar, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QFont
import pandas as pd
from core.processamento import ProcessamentoAtletas
from core.visualizacoes import Visualizacoes

class WorkerProcessamento(QThread):
    progresso = pyqtSignal(int)
    concluido = pyqtSignal(object, object, object, object, object, object)
    erro = pyqtSignal(str)
    
    def __init__(self, processador):
        super().__init__()
        self.processador = processador
    
    def run(self):
        try:
            self.progresso.emit(10)
            
            if not self.processador.carregar_dados():
                self.erro.emit("Falha ao carregar dados")
                return
            
            self.progresso.emit(30)
            self.processador.separar_generos()
            
            self.progresso.emit(50)
            # Processa homens
            df_male_clustered, scaler_m, kmeans_m, _ = self.processador.processar_genero(
                self.processador.df_male, "Masculino"
            )
            
            self.progresso.emit(70)
            # Processa mulheres
            df_female_clustered, scaler_f, kmeans_f, _ = self.processador.processar_genero(
                self.processador.df_female, "Feminino"
            )
            
            self.progresso.emit(90)
            
            # Emitir resultados
            self.concluido.emit(
                df_male_clustered,
                df_female_clustered,
                scaler_m,
                scaler_f,
                kmeans_m,
                kmeans_f
            )
            
            self.progresso.emit(100)
            
        except Exception as e:
            self.erro.emit(str(e))

class AbaDashboard(QWidget):
    dados_processados = pyqtSignal(object, object, object, object, object, object)
    
    def __init__(self):
        super().__init__()
        self.processador = ProcessamentoAtletas()
        self.visualizacoes = Visualizacoes()
        self.worker = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Título
        titulo = QLabel("DASHBOARD - SISTEMA DE RECOMENDAÇÃO DE ESPORTES")
        titulo.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titulo.setStyleSheet("color: #ffffff; padding: 10px;")
        layout.addWidget(titulo)
        
        # Linha divisória
        linha = QFrame()
        linha.setFrameShape(QFrame.Shape.HLine)
        linha.setFrameShadow(QFrame.Shadow.Sunken)
        linha.setStyleSheet("background-color: #7f8c8d;")
        layout.addWidget(linha)
        
        # Grupo de controle
        grupo_controle = QGroupBox("⚙️ CONTROLE DO SISTEMA")
        grupo_controle.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        layout_controle = QVBoxLayout()
        
        # Barra de progresso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 5px;
            }
        """)
        
        # Botões
        layout_botoes = QHBoxLayout()
        self.btn_carregar = QPushButton("📂 Carregar Dados")
        self.btn_processar = QPushButton("⚡ Executar Clustering")
        self.btn_carregar.clicked.connect(self.carregar_dados)  # AQUI ESTÁ A CONEXÃO
        self.btn_processar.clicked.connect(self.executar_clustering)
        self.btn_processar.setEnabled(False)
        
        # Estilizar botões
        for btn in [self.btn_carregar, self.btn_processar]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:disabled {
                    background-color: #bdc3c7;
                }
            """)
        
        layout_botoes.addWidget(self.btn_carregar)
        layout_botoes.addWidget(self.btn_processar)
        layout_botoes.addStretch()
        
        # Status
        self.label_status = QLabel("Status: Aguardando carregamento de dados...")
        self.label_status.setStyleSheet("color: #7f8c8d; font-style: italic;")
        
        layout_controle.addLayout(layout_botoes)
        layout_controle.addWidget(self.progress_bar)
        layout_controle.addWidget(self.label_status)
        
        grupo_controle.setLayout(layout_controle)
        layout.addWidget(grupo_controle)
        
        # Divisor principal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Painel esquerdo - Recomendação
        painel_esquerdo = QWidget()
        layout_esquerdo = QVBoxLayout(painel_esquerdo)
        
        # Grupo de recomendação
        grupo_recomendacao = QGroupBox("🎯 RECOMENDAÇÃO DE ESPORTES")
        grupo_recomendacao.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #2ecc71;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        layout_recomendacao = QFormLayout()
        layout_recomendacao.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Campos de entrada
        self.combo_genero = QComboBox()
        self.combo_genero.addItems(["Masculino", "Feminino"])
        self.combo_genero.setStyleSheet("padding: 5px;")
        
        self.input_idade = QLineEdit()
        self.input_idade.setPlaceholderText("Ex: 25")
        
        self.input_altura = QLineEdit()
        self.input_altura.setPlaceholderText("Ex: 180 (em cm)")
        
        self.input_peso = QLineEdit()
        self.input_peso.setPlaceholderText("Ex: 75 (em kg)")
        
        # Estilizar campos de entrada
        for input_field in [self.input_idade, self.input_altura, self.input_peso]:
            input_field.setStyleSheet("""
                QLineEdit {
                    padding: 8px;
                    border: 1px solid #bdc3c7;
                    border-radius: 3px;
                }
                QLineEdit:focus {
                    border: 2px solid #3498db;
                }
            """)
        
        layout_recomendacao.addRow("🎭 Gênero:", self.combo_genero)
        layout_recomendacao.addRow("📅 Idade:", self.input_idade)
        layout_recomendacao.addRow("📏 Altura (cm):", self.input_altura)
        layout_recomendacao.addRow("⚖️ Peso (kg):", self.input_peso)
        
        self.btn_recomendar = QPushButton("🎯 Recomendar Esportes")
        self.btn_recomendar.clicked.connect(self.recomendar_esportes)
        self.btn_recomendar.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 5px;
                border-radius: 5px;
                font-weight: bold;
                margin-top: 5px;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        
        layout_recomendacao.addRow(self.btn_recomendar)
        
        grupo_recomendacao.setLayout(layout_recomendacao)
        layout_esquerdo.addWidget(grupo_recomendacao)
        
        # Área de resultados da recomendação
        grupo_resultado = QGroupBox("📊 RESULTADO DA RECOMENDAÇÃO")
        grupo_resultado.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #9b59b6;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_resultado = QVBoxLayout()
        self.texto_resultado = QTextEdit()
        self.texto_resultado.setReadOnly(True)
        self.texto_resultado.setMinimumHeight(200)
        self.texto_resultado.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 10px;
                font-family: Consolas, 'Courier New', monospace;
            }
        """)
        
        layout_resultado.addWidget(self.texto_resultado)
        grupo_resultado.setLayout(layout_resultado)
        layout_esquerdo.addWidget(grupo_resultado)
        
        layout_esquerdo.addStretch()
        
        # Painel direito - Visualizações
        painel_direito = QWidget()
        layout_direito = QVBoxLayout(painel_direito)
        
        # Scroll area para visualizações
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: white;
            }
        """)
        
        scroll_widget = QWidget()
        self.layout_visualizacoes = QVBoxLayout(scroll_widget)
        
        # Grupo PCA
        grupo_pca = QGroupBox("📈 VISUALIZAÇÃO PCA DOS CLUSTERS")
        grupo_pca.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e74c3c;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_pca = QVBoxLayout()
        
        # Labels para PCA
        self.label_pca_m = QLabel()
        self.label_pca_m.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_pca_m.setText("Gráfico PCA para Masculino aparecerá aqui após processamento")
        self.label_pca_m.setStyleSheet("""
            QLabel {
                border: 1px dashed #bdc3c7;
                padding: 20px;
                color: #7f8c8d;
            }
        """)
        
        self.label_pca_f = QLabel()
        self.label_pca_f.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_pca_f.setText("Gráfico PCA para Feminino aparecerá aqui após processamento")
        self.label_pca_f.setStyleSheet("""
            QLabel {
                border: 1px dashed #bdc3c7;
                padding: 20px;
                color: #7f8c8d;
                margin-top: 10px;
            }
        """)
        
        layout_pca.addWidget(QLabel("Masculino:"))
        layout_pca.addWidget(self.label_pca_m)
        layout_pca.addWidget(QLabel("Feminino:"))
        layout_pca.addWidget(self.label_pca_f)
        
        grupo_pca.setLayout(layout_pca)
        self.layout_visualizacoes.addWidget(grupo_pca)
        
        # Informações do dataset
        grupo_info = QGroupBox("📊 INFORMAÇÕES DO DATASET")
        grupo_info.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #f39c12;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        
        layout_info = QVBoxLayout()
        self.label_info = QLabel("Dataset não carregado")
        self.label_info.setWordWrap(True)
        self.label_info.setStyleSheet("padding: 10px;")
        
        layout_info.addWidget(self.label_info)
        grupo_info.setLayout(layout_info)
        self.layout_visualizacoes.addWidget(grupo_info)
        
        self.layout_visualizacoes.addStretch()
        scroll.setWidget(scroll_widget)
        layout_direito.addWidget(scroll)
        
        # Adicionar painéis ao splitter
        splitter.addWidget(painel_esquerdo)
        splitter.addWidget(painel_direito)
        splitter.setSizes([400, 800])
        
        layout.addWidget(splitter)
        self.setLayout(layout)
    
    # ========== MÉTODO carregar_dados ==========
    def carregar_dados(self):
        """Carrega os dados do arquivo CSV"""
        try:
            self.label_status.setText("Status: Carregando dados...")
            self.btn_carregar.setEnabled(False)
            
            # Mostrar informações do diretório
            import os
            info_texto = f"""
            🔍 <b>PROCURANDO ARQUIVO:</b><br>
            • Diretório atual: {os.getcwd()}<br>
            • Arquivo procurado: athlete_events.csv<br><br>
            📁 <b>ARQUIVOS NO DIRETÓRIO:</b><br>
            """
            
            # Listar arquivos
            files = os.listdir('.')
            csv_files = [f for f in files if f.endswith('.csv')]
            
            if csv_files:
                info_texto += "✅ <b>Arquivos CSV encontrados:</b><br>"
                for csv_file in csv_files:
                    info_texto += f"   • {csv_file}<br>"
            else:
                info_texto += "❌ <b>Nenhum arquivo CSV encontrado!</b><br>"
            
            self.label_info.setText(info_texto)
            
            # Tentar carregar
            sucesso = self.processador.carregar_dados()
            
            if sucesso:
                # VERIFICAÇÃO CRÍTICA: Garantir que df não é None antes de usar len()
                if self.processador.df is not None and hasattr(self.processador.df, '__len__'):
                    info_texto = f"""
                    ✅ <b>DADOS CARREGADOS COM SUCESSO!</b><br><br>
                    📊 <b>Estatísticas:</b><br>
                    • Total de registros: {len(self.processador.df):,}<br>
                    """
                    
                    # Verificar atributos antes de acessá-los
                    if hasattr(self.processador, 'df_male') and self.processador.df_male is not None:
                        info_texto += f"• Atletas masculinos: {len(self.processador.df_male):,}<br>"
                    else:
                        info_texto += "• Atletas masculinos: (ainda não processado)<br>"
                    
                    if hasattr(self.processador, 'df_female') and self.processador.df_female is not None:
                        info_texto += f"• Atletas femininos: {len(self.processador.df_female):,}<br>"
                    else:
                        info_texto += "• Atletas femininos: (ainda não processado)<br>"
                    
                    # Verificar colunas
                    if hasattr(self.processador.df, 'columns'):
                        info_texto += f"• Colunas disponíveis: {', '.join(self.processador.df.columns)}<br><br>"
                    else:
                        info_texto += "• Colunas disponíveis: (informação não disponível)<br><br>"
                    
                    info_texto += "⚡ <b>Próximo passo:</b> Clique em 'Executar Clustering' para analisar os dados."
                    
                    self.label_info.setText(info_texto)
                    self.label_status.setText("Status: Dados carregados! Pronto para clustering.")
                    self.btn_processar.setEnabled(True)
                    QMessageBox.information(self, "✅ Sucesso", "Dados carregados com sucesso!")
                else:
                    # Caso raro: carregar_dados retornou True mas df é None
                    error_msg = """
                    ⚠️ <b>CARREGAMENTO PARCIAL</b><br><br>
                    O carregamento retornou sucesso, mas os dados não estão disponíveis.<br>
                    Isso pode indicar um problema interno no processador.
                    """
                    self.label_info.setText(error_msg)
                    self.label_status.setText("Status: Erro interno no processamento")
                    QMessageBox.warning(self, "⚠️ Atenção", "Dados carregados mas não disponíveis.")
            else:
                error_msg = """
                ❌ <b>FALHA AO CARREGAR DADOS!</b><br><br>
                <b>Possíveis causas:</b><br>
                1. Arquivo 'athlete_events.csv' não encontrado<br>
                2. Formato do arquivo incorreto<br>
                3. Permissões de leitura insuficientes<br>
                4. Arquivo vazio ou corrompido<br><br>
                <b>Soluções:</b><br>
                • Certifique-se que o arquivo está na mesma pasta do programa<br>
                • Verifique se o arquivo não está corrompido<br>
                • Tente renomear o arquivo para 'athlete_events.csv'<br>
                • Certifique-se que o arquivo tem conteúdo (não está vazio)
                """
                self.label_info.setText(error_msg)
                self.label_status.setText("Status: Falha ao carregar dados!")
                QMessageBox.critical(self, "❌ Erro", "Falha ao carregar dados. Verifique as informações acima.")
                
        except Exception as e:
            self.label_status.setText(f"Status: Erro - {str(e)}")
            error_details = f"""
            ❌ <b>ERRO EXCEPCIONAL:</b><br>
            Tipo: {type(e).__name__}<br>
            Mensagem: {str(e)}<br><br>
            <b>Detalhes técnicos:</b><br>
            Verifique o console para mais informações.
            """
            self.label_info.setText(error_details)
            QMessageBox.critical(self, "❌ Erro Crítico", f"Falha inesperada: {str(e)}")
            
            # Imprimir traceback no console para debugging
            import traceback
            traceback.print_exc()
        finally:
            self.btn_carregar.setEnabled(True)
    
    # ========== MÉTODO executar_clustering ==========
    def executar_clustering(self):
        """Executa o clustering usando thread separada"""
        try:
            # VERIFICAÇÃO PRÉVIA
            if self.processador.df is None or (hasattr(self.processador.df, 'empty') and self.processador.df.empty):
                QMessageBox.warning(self, "⚠️ Atenção", "Por favor, carregue os dados primeiro!")
                return
            
            self.label_status.setText("Status: Iniciando processamento...")
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.btn_processar.setEnabled(False)
            self.btn_carregar.setEnabled(False)
            
            # Criar e configurar worker thread
            self.worker = WorkerProcessamento(self.processador)
            self.worker.progresso.connect(self.atualizar_progresso)
            self.worker.concluido.connect(self.clustering_concluido)
            self.worker.erro.connect(self.clustering_erro)
            self.worker.finished.connect(self.thread_finalizada)
            
            # Iniciar thread
            self.worker.start()
            
        except Exception as e:
            self.label_status.setText(f"Status: Erro - {str(e)}")
            QMessageBox.critical(self, "❌ Erro", f"Falha ao iniciar clustering: {str(e)}")
            self.btn_processar.setEnabled(True)
            self.btn_carregar.setEnabled(True)
            self.progress_bar.setVisible(False)
    
    # ========== MÉTODO atualizar_progresso ==========
    @pyqtSlot(int)
    def atualizar_progresso(self, valor):
        """Atualiza a barra de progresso"""
        self.progress_bar.setValue(valor)
        
        if valor < 30:
            self.label_status.setText("Status: Carregando dados...")
        elif valor < 50:
            self.label_status.setText("Status: Separando por gênero...")
        elif valor < 70:
            self.label_status.setText("Status: Processando dados masculinos...")
        elif valor < 90:
            self.label_status.setText("Status: Processando dados femininos...")
        else:
            self.label_status.setText("Status: Finalizando...")
    
    # ========== MÉTODO clustering_concluido ==========
    @pyqtSlot(object, object, object, object, object, object)
    def clustering_concluido(self, df_male, df_female, scaler_m, scaler_f, kmeans_m, kmeans_f):
        """Callback quando o clustering é concluído com sucesso"""
        try:
            # Atualizar visualizações PCA
            pixmap_pca_m = self.processador.criar_grafico_pca(df_male, "Masculino")
            pixmap_pca_f = self.processador.criar_grafico_pca(df_female, "Feminino")
            
            self.label_pca_m.setPixmap(pixmap_pca_m)
            self.label_pca_f.setPixmap(pixmap_pca_f)
            
            # Atualizar informações
            info_texto = f"""
            ✅ <b>CLUSTERING CONCLUÍDO COM SUCESSO!</b><br><br>
            📊 <b>Resultados:</b><br>
            • Clusters masculinos criados: {df_male['Cluster'].nunique() if df_male is not None and 'Cluster' in df_male.columns else 0}<br>
            • Clusters femininos criados: {df_female['Cluster'].nunique() if df_female is not None and 'Cluster' in df_female.columns else 0}<br>
            • Total atletas processados: {(len(df_male) if df_male is not None else 0) + (len(df_female) if df_female is not None else 0):,}<br>
            • Sistema de recomendação pronto!<br><br>
            🎯 <b>Próximo passo:</b> Preencha os dados do atleta para obter recomendações.
            """
            self.label_info.setText(info_texto)
            
            # Habilitar botão de recomendação
            self.btn_recomendar.setEnabled(True)
            
            # Emitir sinal para outras abas
            self.dados_processados.emit(
                df_male,
                df_female,
                scaler_m,
                scaler_f,
                kmeans_m,
                kmeans_f
            )
            
        except Exception as e:
            print(f"Erro ao processar resultados: {e}")
    
    # ========== MÉTODO clustering_erro ==========
    @pyqtSlot(str)
    def clustering_erro(self, mensagem):
        """Callback quando ocorre erro no clustering"""
        self.label_status.setText(f"Status: Erro - {mensagem}")
        QMessageBox.critical(self, "❌ Erro no Clustering", f"Falha ao executar clustering:\n{mensagem}")
    
    # ========== MÉTODO thread_finalizada ==========
    @pyqtSlot()
    def thread_finalizada(self):
        """Callback quando a thread termina"""
        self.progress_bar.setVisible(False)
        self.label_status.setText("Status: Processamento concluído!")
        self.btn_processar.setEnabled(True)
        self.btn_carregar.setEnabled(True)
        QMessageBox.information(self, "✅ Concluído", "Processamento de clustering concluído com sucesso!")
    
    # ========== MÉTODO recomendar_esportes ==========
    def recomendar_esportes(self):
        """Recomenda esportes baseado nos dados inseridos"""
        try:
            # Validar entrada
            if not self.input_idade.text() or not self.input_altura.text() or not self.input_peso.text():
                QMessageBox.warning(self, "⚠️ Atenção", "Por favor, preencha todos os campos!")
                return
            
            idade = int(self.input_idade.text())
            altura = float(self.input_altura.text())
            peso = float(self.input_peso.text())
            
            # Validações
            if idade < 10 or idade > 100:
                QMessageBox.warning(self, "⚠️ Atenção", "Idade deve estar entre 10 e 100 anos!")
                return
            
            if altura < 100 or altura > 250:
                QMessageBox.warning(self, "⚠️ Atenção", "Altura deve estar entre 100 e 250 cm!")
                return
            
            if peso < 30 or peso > 200:
                QMessageBox.warning(self, "⚠️ Atenção", "Peso deve estar entre 30 e 200 kg!")
                return
            
            # Obter gênero
            genero = "M" if self.combo_genero.currentText() == "Masculino" else "F"
            
            # Fazer recomendação
            resultado = self.processador.recomendar_esportes(genero, idade, altura, peso)
            
            # Exibir resultado
            if resultado.get('erro'):
                self.texto_resultado.setText(f"❌ ERRO: {resultado['erro']}")
            else:
                texto_resultado = f"""
                ✅ <b>ANÁLISE CONCLUÍDA</b><br>
                ═════════════════════════════════════════<br><br>
                
                👤 <b>DADOS DO ATLETA:</b><br>
                • Gênero: {resultado['genero']}<br>
                • Idade: {idade} anos<br>
                • Altura: {altura} cm<br>
                • Peso: {peso} kg<br>
                • IMC: {peso / (altura/100)**2:.1f}<br><br>
                
                🎯 <b>CLUSTER IDENTIFICADO:</b> <span style='color: #e74c3c; font-size: 14pt;'>Cluster {resultado['cluster']}</span><br><br>
                
                📊 <b>CARACTERÍSTICAS DO CLUSTER:</b><br>
                • Idade média: {resultado['detalhes_cluster'].get('Age', 'N/A'):.1f} anos<br>
                • Altura média: {resultado['detalhes_cluster'].get('Height', 'N/A'):.1f} cm<br>
                • Peso médio: {resultado['detalhes_cluster'].get('Weight', 'N/A'):.1f} kg<br>
                • IMC médio: {resultado['detalhes_cluster'].get('IMC', 'N/A'):.1f}<br><br>
                
                🏆 <b>TOP 5 ESPORTES RECOMENDADOS:</b><br>
                """
                
                if resultado['top_esportes']:
                    for i, esporte in enumerate(resultado['top_esportes'], 1):
                        texto_resultado += f"{i}. <b>{esporte['Sport']}</b> - {esporte['Count']} atletas similares<br>"
                else:
                    texto_resultado += "Nenhum esporte encontrado para este cluster.<br>"
                
                texto_resultado += f"""
                <br>⚡ <b>DICA:</b> Baseado nas características físicas, estes esportes têm atletas 
                com medidas similares às suas, o que pode indicar uma melhor adaptação e 
                potencial para desempenho.
                """
                
                self.texto_resultado.setText(texto_resultado)
                
        except ValueError:
            QMessageBox.warning(self, "⚠️ Erro de Entrada", "Por favor, insira valores numéricos válidos!")
        except Exception as e:
            QMessageBox.critical(self, "❌ Erro", f"Falha na recomendação: {str(e)}")