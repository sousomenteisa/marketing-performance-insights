import pandas as pd
import unicodedata
import os

caminho = 'Bronze/geotargets-2026-10-06.csv'

df = pd.read_csv(caminho)

base_geotargets = df.copy()

# Diagnóstico
print(base_geotargets.head(3))
print(base_geotargets.describe())
print(base_geotargets.info())
print(base_geotargets.shape)
print(base_geotargets.columns.to_list())

# Seleção de colunas
colunas_filtro = [
    'Criteria ID',
    'Name',
    'Country Code',
    'Target Type'
]

base_geotargets = base_geotargets[colunas_filtro].copy()

# Função de padronização
def padronizar_texto(serie):

    def remover_acentos(texto):
        decomposto = unicodedata.normalize('NFKD', texto)
        return ''.join(
            c for c in decomposto
            if not unicodedata.combining(c)
        )

    return (
        serie.astype('string')
        .map(remover_acentos, na_action='ignore')
        .astype('string')
        .str.lower()
        .str.replace(r'[\u200b\ufeff]', '', regex=True)
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
        .replace('', pd.NA)
    )

# Aplicando a padronização
base_geotargets[['Name', 'Target Type']] = (
    base_geotargets[['Name', 'Target Type']]
    .apply(padronizar_texto)
)

print(base_geotargets.head())

base_geotargets['Country Code'] = (
    base_geotargets['Country Code']
    .astype('string')
    .str.upper()
)

print(base_geotargets.head())

#Dados duplicados
print('\n======== Dados duplicados ========')
duplicadas = base_geotargets[base_geotargets.duplicated(keep=False)]
print(duplicadas.sort_values(list(base_geotargets.columns)))
print(duplicadas.empty)

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_geotargets[
    base_geotargets.isna().any(axis=1)
]
print(dados_vazios)

#Renomeando valores nulos
base_geotargets = (
    base_geotargets.fillna('nao identificado')
)

#Renomeando colunas
base_geotargets = base_geotargets.rename(columns={
    'Criteria ID': 'ID',
    'Name': 'nome', 
    'Country Code': 'pais_codigo', 
    'Target Type': 'tipo'
})


print(base_geotargets.head(5))
print(base_geotargets['tipo'].value_counts())

os.makedirs('Silver', exist_ok=True)
base_geotargets.to_csv('Silver/base_geotargets.csv', index=False, encoding='utf-8-sig')
print('Base salva no Silver')