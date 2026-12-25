import pandas as pd
import os

# Caminho do arquivo
caminho_meta_ads_regiao = "Silver/base_meta_ads_regiao_v1.csv"

# Leitura
df = pd.read_csv(caminho_meta_ads_regiao)

# Diagnóstico da base
colunas = df.shape[1]
linhas = df.shape[0]

print(f'Quantidade de colunas: {colunas}')
print(f'Quantidade de linhas: {linhas}')
print(f'Dimensões da base: {df.shape}')

# Criando uma cópia
base_meta_ads_regiao = df.copy()

# Criando uma nova coluna
base_meta_ads_regiao['canal'] = 'meta'

# Renomeando valores
base_meta_ads_regiao['regiao'] = base_meta_ads_regiao['regiao'].replace(
    'sao paulo (state)',
    'sao paulo'
)

print(base_meta_ads_regiao['regiao'].value_counts())


# Visualizando os nomes das colunas
print(base_meta_ads_regiao.columns.tolist())

# Diagnóstico da base
colunas = base_meta_ads_regiao.shape[1]
linhas = base_meta_ads_regiao.shape[0]
print(f'Quantidade de colunas: {colunas}')
print(f'Quantidade de linhas: {linhas}')
print(f'Dimensões da base: {base_meta_ads_regiao.shape}')

# Criando a pasta Silver, caso não exista
os.makedirs('Silver', exist_ok=True)

# Exportando a base
base_meta_ads_regiao.to_csv(
    'Silver/base_meta_ads_regiao_v2.csv',
    index=False,
    encoding='utf-8-sig'
)

print('Base salva no Silver')
