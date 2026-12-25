import pandas as pd
import unicodedata
import os 

caminho = "Bronze/Teste Excel.xlsx - Produtos em Promoção.csv"

df = pd.read_csv(caminho)

base_produtos_promocao = df.copy()

print(base_produtos_promocao.head(3))
print(base_produtos_promocao.describe())
print(base_produtos_promocao.info())
print(base_produtos_promocao.isnull().sum())
print(base_produtos_promocao.columns.tolist())
print(base_produtos_promocao.shape)

#padronizar textos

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

#Transformar data
#Datas
print("\n======= Data ========")

colunas_data = ['INICIO', 'FIM' ]

for coluna in colunas_data:
    data_texto = base_produtos_promocao[coluna].astype('string').str.strip()
    padroes = data_texto.str.replace(r'\d', '9', regex=True)
    print(padroes.value_counts(dropna=False))
    data_convertida = pd.to_datetime(data_texto, format='%m/%d/%Y', errors='coerce')
    falhas = data_convertida.isna() & data_texto.notna()
    print("Falhas:", falhas.sum())
    print("Período:", data_convertida.min(), "a", data_convertida.max())
    print("Dia mín/máx:", data_convertida.dt.day.min(), data_convertida.dt.day.max())
    print("Suspeita de inversão:", data_convertida.dt.day.max() <= 12)
    print(data_convertida.dt.to_period('M').value_counts().sort_index())
    if falhas.sum() == 0:
        base_produtos_promocao[coluna] = data_convertida
        print("Convertido:", base_produtos_promocao[coluna].dtype)
    else:
        print("Não convertido. Valores com problema:")
        print(data_texto[falhas].unique()[:20])

print(base_produtos_promocao)


#padronizar textos 


#Converter colunas e nomes de pedido para lowercase 
#remover dados duplicados

#Textos
base_produtos_promocao['Produto'] = (
    padronizar_texto(base_produtos_promocao['Produto'])
)
print(base_produtos_promocao['Produto'].unique())


print(base_produtos_promocao.value_counts(dropna=False))


#Dados duplicados
print('\n======== Dados duplicados ========')
duplicadas = base_produtos_promocao[base_produtos_promocao.duplicated(keep=False)]
excedentes = base_produtos_promocao[base_produtos_promocao.duplicated(keep='first')]

print("Linhas envolvidas:", len(duplicadas))
print("Linhas que sairiam:", len(excedentes))
print("Transações afetadas:", excedentes['SKU'].nunique())
print(duplicadas.sort_values('SKU').head(20))

total_antes = len(base_produtos_promocao)
excedentes.to_csv('pedidos_duplicados_promocao.csv', index=False, encoding='utf-8-sig')

base_produtos_promocao = base_produtos_promocao.drop_duplicates().reset_index(drop=True)

print("Antes:", total_antes)
print("Removidas:", total_antes - len(base_produtos_promocao))
print("Restantes:", len(base_produtos_promocao))

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_produtos_promocao[
      base_produtos_promocao.isna().any(axis=1)
]
print(dados_vazios)

#renomeando colunas
base_produtos_promocao = base_produtos_promocao.rename(columns={
    'SKU': 'id',
    'Produto': 'produto',
    'INICIO': 'inicio_promo',
    'FIM': 'fim_promo',
})

print(base_produtos_promocao.head(5))

if falhas.sum() == 0:
    os.makedirs('Silver', exist_ok=True)
    base_produtos_promocao.to_csv('Silver/base_produtos_promocao.csv', index=False, encoding='utf-8-sig')
    print('Base salva no Silver')
else:
    print('Base não salva: revisar o procedimento')


print(base_produtos_promocao.head(3))
print(base_produtos_promocao.describe())
print(base_produtos_promocao.info())
print(base_produtos_promocao.info())
print(base_produtos_promocao.isnull().sum())
print(base_produtos_promocao.columns.to_list())
print(base_produtos_promocao.shape)

print(base_produtos_promocao['id'].tolist())