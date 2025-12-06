import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from io import BytesIO
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QObject, pyqtSignal

class ProcessamentoAtletas(QObject):
    dados_processados = pyqtSignal(object, object, object, object, object, object)
    
    def __init__(self, caminho_csv="athlete_events.csv"):
        super().__init__()
        self.df = None
        self.df_male = None
        self.df_female = None
        self.df_male_clustered = None
        self.df_female_clustered = None
        self.scaler_m = None
        self.scaler_f = None
        self.kmeans_m = None
        self.kmeans_f = None
        self.caminho_csv = caminho_csv
    
    def carregar_dados(self):
        """Carrega e pré-processa os dados"""
        try:
            print(f"Tentando carregar arquivo: {self.caminho_csv}")
            
            # VERIFICAÇÃO ADICIONADA: Verificar se arquivo existe
            import os
            if not os.path.exists(self.caminho_csv):
                print(f"❌ Arquivo não encontrado: {self.caminho_csv}")
                print(f"📁 Diretório atual: {os.getcwd()}")
                return False
            
            self.df = pd.read_csv(self.caminho_csv)
            print(f"✅ Arquivo carregado. Shape inicial: {self.df.shape}")
            print(f"📋 Colunas: {list(self.df.columns)}")
            
            # Verificar se as colunas necessárias existem
            colunas_necessarias = ["Sex", "Age", "Height", "Weight", "Sport", "Year", "NOC", "Medal"]
            
            # Verificar quais colunas estão faltando
            colunas_faltantes = [col for col in colunas_necessarias if col not in self.df.columns]
            if colunas_faltantes:
                print(f"⚠️  Colunas faltantes: {colunas_faltantes}")
                return False
            
            # Seleciona colunas úteis
            self.df = self.df[colunas_necessarias].copy()
            
            # Remove duplicatas
            antes = len(self.df)
            self.df = self.df.drop_duplicates()
            print(f"🗑️  Removidas {antes - len(self.df)} duplicatas")
            print(f"📊 Após remover duplicatas: {self.df.shape}")
            
            # Remove linhas sem idade/altura/peso
            antes = len(self.df)
            self.df = self.df.dropna(subset=["Age", "Height", "Weight"])
            print(f"🗑️  Removidas {antes - len(self.df)} linhas com valores nulos")
            print(f"📊 Após remover nulos: {self.df.shape}")
            
            # Preenche medalhas ausentes
            self.df["Medal"] = self.df["Medal"].fillna("None")
            
            # Cria IMC
            self.df["IMC"] = self.df["Weight"] / ((self.df["Height"] / 100) ** 2)
            
            print(f"✅ Processamento concluído!")
            print(f"📊 Shape final: {self.df.shape}")
            print(f"👥 Distribuição por gênero:\n{self.df['Sex'].value_counts()}")
            
            return True
        
        except FileNotFoundError:
            print(f"❌ Arquivo não encontrado: {self.caminho_csv}")
            return False
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()  # Isso mostrará a linha exata do erro
            return False
    
    def separar_generos(self):
        """Separa dados por gênero"""
        try:
            # VERIFICAÇÃO CRÍTICA ADICIONADA
            if self.df is None or self.df.empty:
                print("❌ DataFrame vazio ou None em separar_generos()")
                # Inicializar DataFrames vazios para evitar erros posteriores
                self.df_male = pd.DataFrame()
                self.df_female = pd.DataFrame()
                return
            
            if "Sex" not in self.df.columns:
                print("⚠️  Coluna 'Sex' não encontrada no DataFrame")
                self.df_male = pd.DataFrame()
                self.df_female = pd.DataFrame()
                return
            
            # Separar por gênero
            self.df_male = self.df[self.df["Sex"] == "M"].copy()
            self.df_female = self.df[self.df["Sex"] == "F"].copy()
            
            print(f"👨 Homens: {self.df_male.shape}")
            print(f"👩 Mulheres: {self.df_female.shape}")
            
            # Verificar se há dados suficientes
            if len(self.df_male) == 0:
                print("⚠️  AVISO: Nenhum dado masculino encontrado!")
            if len(self.df_female) == 0:
                print("⚠️  AVISO: Nenhum dado feminino encontrado!")
                
        except Exception as e:
            print(f"❌ Erro ao separar gêneros: {e}")
            # Inicializar DataFrames vazios para evitar erros posteriores
            self.df_male = pd.DataFrame()
            self.df_female = pd.DataFrame()
    
    def processar_genero(self, df_genero, rotulo_genero):
        """Processa clustering para um gênero específico"""
        try:
            print(f"\nPROCESSANDO: {rotulo_genero}")
            
            # VERIFICAÇÃO ADICIONADA
            if df_genero is None or df_genero.empty:
                print(f"❌ DataFrame {rotulo_genero} vazio ou None")
                return None, None, None, None
            
            # One-hot encoding
            df_encoded = pd.get_dummies(
                df_genero,
                columns=["Sport", "NOC", "Medal"],
                drop_first=True
            )
            
            numeric_cols = ["Age", "Height", "Weight", "IMC", "Year"]
            
            # Verificar se as colunas numéricas existem
            for col in numeric_cols:
                if col not in df_encoded.columns:
                    print(f"⚠️  Coluna {col} não encontrada no DataFrame {rotulo_genero}")
            
            scaler = StandardScaler()
            df_encoded[numeric_cols] = scaler.fit_transform(df_encoded[numeric_cols])
            
            # Clustering somente com colunas numéricas
            X = df_encoded[numeric_cols]
            
            kmeans = KMeans(n_clusters=6, random_state=42)
            clusters = kmeans.fit_predict(X)
            
            df_genero["Cluster"] = clusters
            
            print(f"✅ Clustering concluído para {rotulo_genero}. Clusters criados: {len(np.unique(clusters))}")
            
            return df_genero, scaler, kmeans, numeric_cols
            
        except Exception as e:
            print(f"❌ Erro ao processar gênero {rotulo_genero}: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None, None, None, None
                
        
    def executar_clustering(self):
        """Executa todo o pipeline de clustering"""
        try:
            if self.df is None:
                if not self.carregar_dados():
                    return False
            
            self.separar_generos()
            
            # Processa homens
            self.df_male_clustered, self.scaler_m, self.kmeans_m, num_cols_m = self.processar_genero(
                self.df_male, "Masculino"
            )
            
            # Processa mulheres
            self.df_female_clustered, self.scaler_f, self.kmeans_f, num_cols_f = self.processar_genero(
                self.df_female, "Feminino"
            )
            
            # Verificar se o clustering foi bem-sucedido
            if (self.df_male_clustered is not None and self.df_female_clustered is not None and
                self.scaler_m is not None and self.scaler_f is not None and
                self.kmeans_m is not None and self.kmeans_f is not None):
                
                # Emite sinal com os resultados
                self.dados_processados.emit(
                    self.df_male_clustered,
                    self.df_female_clustered,
                    self.scaler_m,
                    self.scaler_f,
                    self.kmeans_m,
                    self.kmeans_f
                )
                
                return True
            else:
                print("Erro: Algum componente do clustering falhou")
                return False
                
        except Exception as e:
            print(f"Erro ao executar clustering: {e}")
            return False
    
    def criar_grafico_pca(self, df_clustered, rotulo_genero):
        """Cria gráfico PCA para um gênero"""
        try:
            if df_clustered is None or df_clustered.empty:
                # Retornar gráfico vazio
                fig = Figure(figsize=(10, 6))
                canvas = FigureCanvasAgg(fig)
                ax = fig.add_subplot(111)
                ax.text(0.5, 0.5, 'Sem dados disponíveis', 
                       horizontalalignment='center',
                       verticalalignment='center',
                       transform=ax.transAxes)
                ax.set_title(f"Clusters - {rotulo_genero}")
                
                buf = BytesIO()
                fig.savefig(buf, format='png', dpi=100)
                buf.seek(0)
                pixmap = QPixmap()
                pixmap.loadFromData(buf.getvalue())
                return pixmap
            
            numeric_cols = ["Age", "Height", "Weight", "IMC", "Year"]
            X = df_clustered[numeric_cols]
            
            # PCA
            pca = PCA(n_components=2)
            pca_result = pca.fit_transform(X)
            
            # Criar figura
            fig = Figure(figsize=(10, 6))
            canvas = FigureCanvasAgg(fig)
            ax = fig.add_subplot(111)
            
            scatter = ax.scatter(pca_result[:, 0], pca_result[:, 1], 
                               c=df_clustered["Cluster"], cmap="viridis", s=30, alpha=0.7)
            ax.set_title(f"Clusters - {rotulo_genero} (PCA + K-Means)")
            ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
            ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
            
            # Adicionar colorbar
            plt.colorbar(scatter, ax=ax, label='Cluster')
            
            fig.tight_layout()
            
            # Converter para QPixmap
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100)
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            
            return pixmap
            
        except Exception as e:
            print(f"Erro ao criar gráfico PCA: {e}")
            # Retornar gráfico de erro
            fig = Figure(figsize=(10, 6))
            canvas = FigureCanvasAgg(fig)
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, f'Erro ao criar gráfico: {str(e)}', 
                   horizontalalignment='center',
                   verticalalignment='center',
                   transform=ax.transAxes)
            ax.set_title(f"Clusters - {rotulo_genero}")
            
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100)
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            
            return pixmap
    
    def recomendar_esportes(self, sexo, idade, altura, peso):
        """Recomenda esportes baseado nas características"""
        try:
            if sexo.upper() == "M":
                scaler = self.scaler_m
                kmeans = self.kmeans_m
                df_clustered = self.df_male_clustered
                genero_label = "Masculino"
            else:
                scaler = self.scaler_f
                kmeans = self.kmeans_f
                df_clustered = self.df_female_clustered
                genero_label = "Feminino"
            
            # Verificar se os modelos estão disponíveis
            if scaler is None or kmeans is None or df_clustered is None:
                return {
                    "cluster": -1,
                    "genero": genero_label,
                    "top_esportes": [],
                    "detalhes_cluster": {},
                    "erro": "Modelo não disponível. Execute o clustering primeiro."
                }
            
            # Calcula IMC
            imc = peso / (altura/100)**2
            
            # Cria entrada para predição
            entrada = pd.DataFrame([{
                "Age": idade,
                "Height": altura,
                "Weight": peso,
                "IMC": imc,
                "Year": 2020
            }])
            
            # Normaliza
            entrada_scaled = scaler.transform(entrada)
            
            # Prediz cluster
            cluster_pred = kmeans.predict(entrada_scaled)[0]
            
            # Esportes desse cluster
            df_cluster = df_clustered[df_clustered["Cluster"] == cluster_pred]
            
            if not df_cluster.empty:
                esportes_tabela = (
                    df_cluster.groupby("Sport")
                    .size()
                    .reset_index(name="Count")
                    .sort_values("Count", ascending=False)
                )
                
                top_esportes = esportes_tabela.head(5).to_dict(orient='records')
                detalhes_cluster = df_cluster[["Age", "Height", "Weight", "IMC"]].mean().to_dict()
            else:
                top_esportes = []
                detalhes_cluster = {}
            
            return {
                "cluster": cluster_pred,
                "genero": genero_label,
                "top_esportes": top_esportes,
                "detalhes_cluster": detalhes_cluster,
                "erro": None
            }
            
        except Exception as e:
            print(f"Erro ao recomendar esportes: {e}")
            return {
                "cluster": -1,
                "genero": "Desconhecido",
                "top_esportes": [],
                "detalhes_cluster": {},
                "erro": f"Erro na recomendação: {str(e)}"
            }