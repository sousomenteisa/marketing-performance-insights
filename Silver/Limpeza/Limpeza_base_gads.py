
#Preparar o ambiente 

#Importação bibliotecas
import pandas as pd
import unicodedata
import os

#Caminho da pasta
caminho = "Bronze/BI_Base_teste.xlsx - base_gads.csv"

#Leitura
df = pd.read_csv(caminho)

#Funções
def padronizar_texto(serie):
    def remover_acentos(texto):
        decomposto = unicodedata.normalize('NFKD', texto)
        return ''.join(c for c in decomposto if not unicodedata.combining(c))

    return(
        serie.astype('string')
        .map(remover_acentos, na_action='ignore')
        .astype('string')
        .str.lower()
        .str.replace(r'[\u200b\ufeff]', '', regex=True)
        .str.replace(r'\s+', ' ', regex=True) #espaços duplicados viram um só
        .str.strip()
        .replace('', pd.NA) #texto vazio vira nulo

    )
    

base_gads_silver = df.copy()


#1 Dianóstico da base 
print(df.head(3))
print(df.shape)
print(df.info())
print(df.describe())
print(df.nunique())
print(df.isnull().sum())
print(df.columns.to_list())


#Padronizaçōes a fazer:
#Remover State of
#Colocar todos os valores(string) em lower case
#Converter conversões para integers
#Analisar outliers 

#Padronizações:

#Textos
base_gads_silver['Region'] = (
    padronizar_texto(base_gads_silver['Region'])
    .str.replace(r'^state of\s+', '', regex=True)
)
print(base_gads_silver['Region'].unique())

#Datas
data_texto = base_gads_silver['Date'].astype('string').str.strip()
padroes = data_texto.str.replace(r'\d', '9', regex=True)
print(padroes.value_counts(dropna=False))

formato_iso = pd.to_datetime(data_texto, format='%Y-%m-%d %H:%M:%S', errors='coerce')
base_gads_silver['Date'] = formato_iso
falhas = base_gads_silver['Date'].isnull() & data_texto.notnull()
suspeita_inversao = (formato_iso.dt.day.max() <= 12)
print(base_gads_silver.head(3))
print(base_gads_silver['Date'].dtype)
print("falhas", falhas.sum())
print(formato_iso.dt.to_period('M').value_counts().sort_index())
print(formato_iso.dt.day.max())
print(formato_iso.dt.day.min())
print(base_gads_silver.shape[0])
print(base_gads_silver.shape[1])
print(suspeita_inversao)

#Conversão para integer
base_gads_silver['Conversions'] = base_gads_silver['Conversions'].astype(int)
print(base_gads_silver['Conversions'].dtype)

#Dados duplicados
duplicadas = base_gads_silver[base_gads_silver.duplicated(keep=False)]
print(duplicadas.sort_values(list(base_gads_silver.columns)))

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_gads_silver[
    base_gads_silver.isna().any(axis=1)
]
print(dados_vazios)

base_gads_silver = base_gads_silver.rename(columns={
    'Date': 'data',
    'Region': 'regiao',
    'Cost': 'custo',
    'Impressions': 'impressoes',
    'Clicks': 'cliques',
    'Conversions': 'conversoes'
})

print(base_gads_silver.head(3))

print(base_gads_silver.columns.to_list())

if falhas.sum() == 0 and not suspeita_inversao:
    os.makedirs('Silver', exist_ok=True)
    base_gads_silver.to_csv('Silver/base_gads_v1.csv', index=False, encoding='utf-8-sig')
    print('Base salva no Silver')
else:
    print('Base não salva: revisar o procedimento')



print(base_gads_silver['regiao'].value_counts(dropna=False))












    







