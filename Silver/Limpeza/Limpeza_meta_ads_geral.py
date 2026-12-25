#Preparar o ambiente 

#Importação bibliotecas
import pandas as pd
import unicodedata
import os

#Caminho da pasta
caminho = "Bronze/BI_Base_teste.xlsx - base_meta-ads-geral.csv"

#Leitura
df = pd.read_csv(caminho)

base_meta_ads_geral_silver = df.copy()


#1 Diagnóstico da base 
print("/n=======Diagnóstico da base========")
print(df.head(3))
print(df.shape)
print(df.info())
print(df.describe())
print(df.nunique())
print(df.isnull().sum())
print(df.columns.to_list())

#Datas
print("/n=======Data========")
data_texto = base_meta_ads_geral_silver['Date'].astype('string').str.strip()
padroes = data_texto.str.replace(r'\d', '9', regex=True)
print(padroes.value_counts(dropna=False))

formato_iso = pd.to_datetime(data_texto, format='%Y-%m-%d %H:%M:%S', errors='coerce')
base_meta_ads_geral_silver['Date'] = formato_iso
falhas = base_meta_ads_geral_silver['Date'].isnull() & data_texto.notnull()
suspeita_inversao = (formato_iso.dt.day.max() <= 12)
print(base_meta_ads_geral_silver.head(3))
print(base_meta_ads_geral_silver['Date'].dtype)
print(falhas.sum())
print(formato_iso.dt.to_period('M').value_counts().sort_index())
print(formato_iso.dt.day.max())
print(formato_iso.dt.day.min())
print(base_meta_ads_geral_silver.shape[0])
print(base_meta_ads_geral_silver.shape[1])
print(suspeita_inversao)


#Dados duplicados
duplicadas = base_meta_ads_geral_silver[base_meta_ads_geral_silver.duplicated(keep=False)]
print(duplicadas.sort_values(list(base_meta_ads_geral_silver.columns)))

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_meta_ads_geral_silver[
    base_meta_ads_geral_silver.isna().any(axis=1)
]
print(dados_vazios)

#renomeando colunas
base_meta_ads_geral_silver = base_meta_ads_geral_silver.rename(columns={
    'Date': 'data',
    'Total Cost': 'custo',
    'Impressions': 'impressoes',
    'Clicks': 'cliques',
    'Messaging conversations started': 'leads'
})

print(base_meta_ads_geral_silver.head(5))

if falhas.sum() == 0 and not suspeita_inversao:
    os.makedirs('Silver', exist_ok=True)
    base_meta_ads_geral_silver.to_csv('Silver/base_meta_ads_geral_v1.csv', index=False, encoding='utf-8-sig')
    print('Base salva no Silver')
else:
    print('Base não salva: revisar o procedimento')