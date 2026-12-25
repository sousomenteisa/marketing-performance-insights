import pandas as pd
import unicodedata
import os 

caminho = "Bronze/Teste Excel.xlsx - Base de dados.csv"

df = pd.read_csv(caminho)

base_pedidos = df.copy()

print(base_pedidos.head(3))
print(base_pedidos.describe())
print(base_pedidos.info())
print(base_pedidos.isnull().sum())
print(base_pedidos.columns.to_list())
print(base_pedidos.shape)


colunas = ['Data', 'Transação', 'Cod Produto', 'Produto', 'QTD', 'Vl. Unitliquido', 'Vl Liquido']
base_pedidos = base_pedidos[colunas]


print(base_pedidos.columns.to_list())
print(base_pedidos.shape)


#Transformar data
#Transformar QTD para int
#transformar valor unitario para float
#transformar valor liquido para float
#padronizar textos 
#Converter colunas e nomes de pedido para lowercase 
#remover dados duplicados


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
data_texto = base_pedidos['Data'].astype('string').str.strip()
padroes = data_texto.str.replace(r'\d', '9', regex=True)
print(padroes.value_counts(dropna=False))

# Origem: mês/dia/ano (aceita com ou sem zero à esquerda)
data_convertida = pd.to_datetime(data_texto, format='%m/%d/%Y', errors='coerce')

# Valida antes de sobrescrever
falhas = data_convertida.isna() & data_texto.notna()
print("Falhas:", falhas.sum())
print("Período:", data_convertida.min(), "a", data_convertida.max())
print("Dia mín/máx:", data_convertida.dt.day.min(), data_convertida.dt.day.max())
print("Suspeita de inversão:", data_convertida.dt.day.max() <= 12)
print(data_convertida.dt.to_period('M').value_counts().sort_index())

if falhas.sum() == 0:
    base_pedidos['Data'] = data_convertida
    print("Convertido:", base_pedidos['Data'].dtype)
else:
    print("Não convertido. Valores com problema:")
    print(data_texto[falhas].unique()[:20])

print(base_pedidos)

#Transformar QTD para int
print("\n======= QTD ========")
qtd_texto = base_pedidos['QTD'].astype('string').str.strip()
qtd_num = pd.to_numeric(qtd_texto.str.replace(',', '.', regex=False), errors='coerce')

falhas = qtd_num.isna() & qtd_texto.notna()
print("Falhas:", falhas.sum())

if falhas.sum() == 0:
    decimal = (qtd_num % 1 != 0).fillna(False).astype(bool)
    total_antes = len(base_pedidos)

    # 1. Separa e salva
    pedidos_verificar = base_pedidos[decimal].copy()
    pedidos_verificar.to_csv('pedidos_qtd_verificar.csv', index=False, encoding='utf-8-sig')

    # 2. Tira da base e converte para inteiro
    base_pedidos = base_pedidos[~decimal].copy()
    base_pedidos['QTD'] = qtd_num[~decimal].astype('Int64')

    # 3. Confere
    print("Antes:", total_antes)
    print("Separados:", len(pedidos_verificar))
    print("Restantes:", len(base_pedidos))
    print("Conferência:", total_antes == len(pedidos_verificar) + len(base_pedidos))
    print("Tipo:", base_pedidos['QTD'].dtype)
else:
    print("Não convertido. Valores com problema:")
    print(qtd_texto[falhas].unique()[:20])


#transformar valore para float
for col in ['Vl. Unitliquido', 'Vl Liquido']:
    print(f"\n======= {col} ========")
    texto = base_pedidos[col].astype('string').str.strip()
    print(texto.str.replace(r'\d', '9', regex=True).value_counts(dropna=False))

#transformar valores para float
def converter_valor(coluna):
    texto = coluna.astype('string').str.strip()
    numero = pd.to_numeric(
        texto.str.replace('.', '', regex=False)    # tira o ponto de milhar
             .str.replace(',', '.', regex=False),  # vírgula decimal vira ponto
        errors='coerce'
    )
    falhas = numero.isna() & texto.notna()
    print(f"{coluna.name} | falhas: {falhas.sum()}")
    if falhas.sum() > 0:
        print(texto[falhas].unique()[:20])
        return coluna   # mantém o original se houver problema
    return numero.astype('float64')

for col in ['Vl. Unitliquido', 'Vl Liquido']:
    base_pedidos[col] = converter_valor(base_pedidos[col])

print(base_pedidos[['Vl. Unitliquido', 'Vl Liquido']].dtypes)
print(base_pedidos[['Vl. Unitliquido', 'Vl Liquido']].describe())


diferenca = (base_pedidos['QTD'] * base_pedidos['Vl. Unitliquido'] - base_pedidos['Vl Liquido']).abs()
tolerancia = 0.01 + 0.005 * base_pedidos['QTD'].abs()   # arredondamento do unitário

divergentes = base_pedidos[diferenca > tolerancia]
print("Divergentes:", len(divergentes))
print(divergentes.head(20))

#padronizar textos 


#Converter colunas e nomes de pedido para lowercase 
#remover dados duplicados

#Textos
base_pedidos['Produto'] = (
    padronizar_texto(base_pedidos['Produto'])
)
print(base_pedidos['Produto'].unique())

#base_pedidos['Region'] = base_pedidos['Region'].replace(
#    'unknown', 'desconhecido')

print(base_pedidos.value_counts(dropna=False))


#Dados duplicados
print('\n======== Dados duplicados ========')
duplicadas = base_pedidos[base_pedidos.duplicated(keep=False)]
excedentes = base_pedidos[base_pedidos.duplicated(keep='first')]

print("Linhas envolvidas:", len(duplicadas))
print("Linhas que sairiam:", len(excedentes))
print("Transações afetadas:", excedentes['Transação'].nunique())
print("Valor que sairia:", round(excedentes['Vl Liquido'].sum(), 2))
print(duplicadas.sort_values(['Transação', 'Cod Produto']).head(20))

total_antes = len(base_pedidos)
excedentes.to_csv('pedidos_duplicados.csv', index=False, encoding='utf-8-sig')

base_pedidos = base_pedidos.drop_duplicates().reset_index(drop=True)

print("Antes:", total_antes)
print("Removidas:", total_antes - len(base_pedidos))
print("Restantes:", len(base_pedidos))

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_pedidos[
      base_pedidos.isna().any(axis=1)
]
print(dados_vazios)

#renomeando colunas
base_pedidos = base_pedidos.rename(columns={
    'Data': 'data',
    'Transação': 'transacao',
    'Cod Produto': 'id',
    'Produto': 'produto',
    'QTD': 'qtd',
    'Vl. Unitliquido': 'unitario',
    'Vl Liquido': 'total'
})

print(base_pedidos.head(5))

if falhas.sum() == 0:
    os.makedirs('Silver', exist_ok=True)
    base_pedidos.to_csv('Silver/base_pedidos.csv', index=False, encoding='utf-8-sig')
    print('Base salva no Silver')
else:
    print('Base não salva: revisar o procedimento')


print(base_pedidos.head(3))
print(base_pedidos.describe())
print(base_pedidos.info())
print(base_pedidos.info())
print(base_pedidos.isnull().sum())
print(base_pedidos.columns.to_list())
print(base_pedidos.shape)