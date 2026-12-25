import pandas as pd
import os

caminho_gads = "Silver/base_gads_v1.csv"

df = pd.read_csv(caminho_gads)

colunas = df.shape[1]
linhas = df.shape[0]

print(f'Quantidade de colunas: {colunas}')
print(f'Quantidade de linhas: {linhas}')
print(f'Dimensões da base: {df.shape}')

base_gads = df.copy()

base_gads_colunas = base_gads.columns.tolist()

regioes_unicas = base_gads['regiao'].unique()

print(regioes_unicas.tolist())
print(base_gads_colunas)

filtro = base_gads['regiao'].str.startswith('undefined id', na=False)
resultado = base_gads[filtro]
print(resultado['regiao'].value_counts())

base_gads['regiao'] = base_gads['regiao'].str.replace(
    'undefined id geotargetconstants/',
    '',
    regex=False
)

regioes_unicas = base_gads['regiao'].unique()
print(regioes_unicas.tolist())


base_gads['canal'] = 'google'

print(base_gads.columns.to_list())

os.makedirs('Silver', exist_ok=True)
base_gads.to_csv('Silver/base_gads_v2.csv', index=False, encoding='utf-8-sig')
print('Base salva no Silver')





