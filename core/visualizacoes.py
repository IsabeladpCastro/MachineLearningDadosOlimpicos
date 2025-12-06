import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from io import BytesIO
from PyQt6.QtGui import QPixmap
import numpy as np

class Visualizacoes:
    @staticmethod
    def criar_grafico_barras(dados, titulo, rotulo_x, rotulo_y):
        """Cria gráfico de barras"""
        try:
            if dados.empty or len(dados) == 0:
                # Retornar gráfico vazio
                fig = Figure(figsize=(10, 6))
                canvas = FigureCanvasAgg(fig)
                ax = fig.add_subplot(111)
                ax.text(0.5, 0.5, 'Sem dados disponíveis', 
                       horizontalalignment='center',
                       verticalalignment='center',
                       transform=ax.transAxes,
                       fontsize=12)
                ax.set_title(titulo)
                ax.set_axis_off()
            else:
                fig = Figure(figsize=(10, 6))
                canvas = FigureCanvasAgg(fig)
                ax = fig.add_subplot(111)
                
                # Ordenar dados para melhor visualização
                dados = dados.sort_values(rotulo_y, ascending=False)
                
                barras = ax.bar(range(len(dados)), dados[rotulo_y], color='skyblue', edgecolor='black')
                ax.set_title(titulo, fontsize=14, fontweight='bold')
                ax.set_xlabel(rotulo_x)
                ax.set_ylabel(rotulo_y)
                
                # Definir labels do eixo X
                ax.set_xticks(range(len(dados)))
                ax.set_xticklabels(dados[rotulo_x], rotation=45, ha='right')
                
                # Adicionar valores nas barras
                for bar in barras:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                           f'{int(height)}', ha='center', va='bottom')
                
                fig.tight_layout()
            
            # Converter para QPixmap
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            
            return pixmap
            
        except Exception as e:
            print(f"Erro ao criar gráfico: {e}")
            # Retornar gráfico de erro
            fig = Figure(figsize=(10, 6))
            canvas = FigureCanvasAgg(fig)
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, f'Erro: {str(e)}', 
                   horizontalalignment='center',
                   verticalalignment='center',
                   transform=ax.transAxes,
                   fontsize=12)
            ax.set_title(titulo)
            ax.set_axis_off()
            
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100)
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            
            return pixmap
    
    @staticmethod
    def analisar_esportes_por_cluster(df_clustered, genero_label):
        """Analisa esportes por cluster"""
        try:
            if df_clustered is None or df_clustered.empty or 'Cluster' not in df_clustered.columns:
                return [], pd.DataFrame()
            
            # Criar tabela de esportes por cluster
            tabela_esportes = (
                df_clustered.groupby(["Cluster", "Sport"])
                .size()
                .reset_index(name="Count")
                .sort_values(["Cluster", "Count"], ascending=[True, False])
            )
            
            graficos = []
            
            # Criar gráfico para cada cluster
            clusters_unicos = sorted(df_clustered["Cluster"].unique())
            
            for cl in clusters_unicos:
                # Top 10 esportes para este cluster
                top_esportes = tabela_esportes[tabela_esportes["Cluster"] == cl].head(10)
                
                if not top_esportes.empty:
                    pixmap = Visualizacoes.criar_grafico_barras(
                        top_esportes,
                        f"Top 10 Esportes - Cluster {cl} ({genero_label})",
                        "Sport",
                        "Count"
                    )
                    
                    graficos.append({
                        "cluster": cl,
                        "pixmap": pixmap,
                        "dados": top_esportes
                    })
                else:
                    # Criar gráfico vazio para clusters sem dados
                    pixmap = Visualizacoes.criar_grafico_barras(
                        pd.DataFrame(),
                        f"Top 10 Esportes - Cluster {cl} ({genero_label})",
                        "Sport",
                        "Count"
                    )
                    
                    graficos.append({
                        "cluster": cl,
                        "pixmap": pixmap,
                        "dados": pd.DataFrame()
                    })
            
            return graficos, tabela_esportes
            
        except Exception as e:
            print(f"Erro na análise de esportes: {e}")
            return [], pd.DataFrame()
    
    @staticmethod
    def interpretar_clusters(df_clustered, genero_label):
        """Interpreta os clusters"""
        try:
            if df_clustered is None or df_clustered.empty or 'Cluster' not in df_clustered.columns:
                return ["Sem dados disponíveis para análise."], pd.DataFrame()
            
            # Calcular resumo estatístico
            colunas_numericas = ["Age", "Height", "Weight", "IMC"]
            colunas_disponiveis = [col for col in colunas_numericas if col in df_clustered.columns]
            
            if not colunas_disponiveis:
                return ["Nenhuma coluna numérica disponível para análise."], pd.DataFrame()
            
            resumo = df_clustered.groupby("Cluster")[colunas_disponiveis].mean()
            
            interpretacoes = []
            
            for cl in sorted(resumo.index):
                linha = resumo.loc[cl]
                interpretacao = f"📊 CLUSTER {cl} ({genero_label.upper()})\n"
                interpretacao += "═" * 40 + "\n"
                
                # Adicionar estatísticas
                if 'Age' in colunas_disponiveis:
                    interpretacao += f"• Idade média: {linha['Age']:.1f} anos\n"
                if 'Height' in colunas_disponiveis:
                    interpretacao += f"• Altura média: {linha['Height']:.1f} cm\n"
                if 'Weight' in colunas_disponiveis:
                    interpretacao += f"• Peso médio: {linha['Weight']:.1f} kg\n"
                if 'IMC' in colunas_disponiveis:
                    interpretacao += f"• IMC médio: {linha['IMC']:.1f}\n"
                
                interpretacao += "\n🎯 PERFIL DO ATLETA:\n"
                
                # Análise de perfil (apenas se tivermos todas as colunas necessárias)
                if all(col in colunas_disponiveis for col in ['Height', 'Weight', 'IMC']):
                    altura_media_geral = resumo["Height"].mean()
                    peso_medio_geral = resumo["Weight"].mean()
                    imc_medio_geral = resumo["IMC"].mean()
                    
                    if linha["Height"] > altura_media_geral and linha["Weight"] > peso_medio_geral:
                        interpretacao += "Atletas altos e pesados\n"
                        interpretacao += "→ Esportes de força/explosão: remo, basquete, handebol, vôlei\n"
                    elif linha["IMC"] < imc_medio_geral:
                        interpretacao += "Atletas leves\n"
                        interpretacao += "→ Esportes técnicos/ágil: ginástica, saltos, tênis de mesa, corrida\n"
                    else:
                        interpretacao += "Atletas com medidas intermediárias\n"
                        interpretacao += "→ Esportes gerais: atletismo, natação, judô, futebol\n"
                else:
                    interpretacao += "Dados insuficientes para análise de perfil\n"
                
                interpretacoes.append(interpretacao)
            
            return interpretacoes, resumo
            
        except Exception as e:
            print(f"Erro na interpretação de clusters: {e}")
            return [f"Erro na interpretação: {str(e)}"], pd.DataFrame()
    
    @staticmethod
    def criar_grafico_distribuicao_clusters(df_clustered, genero_label):
        """Cria gráfico de distribuição dos clusters"""
        try:
            if df_clustered is None or df_clustered.empty or 'Cluster' not in df_clustered.columns:
                return None
            
            # Calcular distribuição
            distribuicao = df_clustered['Cluster'].value_counts().sort_index()
            total = len(df_clustered)
            
            fig = Figure(figsize=(10, 6))
            canvas = FigureCanvasAgg(fig)
            ax = fig.add_subplot(111)
            
            # Gráfico de pizza
            cores = plt.cm.Set3(np.arange(len(distribuicao)) / len(distribuicao))
            wedges, texts, autotexts = ax.pie(distribuicao.values, 
                                             labels=[f'Cluster {i}' for i in distribuicao.index],
                                             autopct=lambda pct: f'{pct:.1f}%\n({int(pct*total/100)})',
                                             startangle=90,
                                             colors=cores)
            
            ax.set_title(f'Distribuição de Atletas por Cluster\n{genero_label}', fontsize=14, fontweight='bold')
            
            # Converter para QPixmap
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            
            return pixmap
            
        except Exception as e:
            print(f"Erro ao criar gráfico de distribuição: {e}")
            return None