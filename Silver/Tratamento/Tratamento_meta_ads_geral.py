import pandas as pd
import os

# Caminho do arquivo
caminho_meta_ads_geral = "Silver/base_meta_ads_geral_v1.csv"

# Leitura
df = pd.read_csv(caminho_meta_ads_geral)

# Diagnóstico da base
colunas = df.shape[1]
linhas = df.shape[0]

print(f'Quantidade de colunas: {colunas}')
print(f'Quantidade de linhas: {linhas}')
print(f'Dimensões da base: {df.shape}')

# Criando uma cópia
base_meta_ads_geral = df.copy()

# Criando uma nova coluna
base_meta_ads_geral['canal'] = 'meta'

# Visualizando os nomes das colunas
print(base_meta_ads_geral.columns.tolist())

# Criando a pasta Silver, caso não exista
os.makedirs('Silver', exist_ok=True)

# Exportando a base
base_meta_ads_geral.to_csv(
    'Silver/base_meta_ads_geral_v2.csv',
    index=False,
    encoding='utf-8-sig'
)

print('Base salva no Silver')

