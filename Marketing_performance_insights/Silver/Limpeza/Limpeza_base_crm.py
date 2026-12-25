#importando pandas
import pandas as pd
import unicodedata
import os


#Função para padronizar textos: minúsculas, sem acentos e sem espaços extras (mantém os nulos)
def padronizar_texto(serie):

    def remover_acentos(texto):
        decomposto = unicodedata.normalize('NFKD', texto)
        return ''.join(c for c in decomposto if not unicodedata.combining(c))

    return (
        serie.astype('string')
        .map(remover_acentos, na_action='ignore')
        .astype('string')
        .str.lower()
        .str.replace(r'\s+', ' ', regex=True)   #espaços duplicados viram um só
        .str.strip()
        .replace('', pd.NA)                     #texto vazio vira nulo
    )


#Importando a base de dados
caminho_base_crm = "Bronze/BI_Base_teste.xlsx - base_crm.csv"

#Importando o arquivo csv
base_crm = pd.read_csv(caminho_base_crm)


#Fazendo um diagnóstico da base de dados
#3 primeiras linhas
print("\n====== Primeiras Linhas ======")
print(base_crm.head(3))

#Formato
print("\n======Formato======")
print(base_crm.shape)

#Puxando Informações da base (Tipo de coluna, não nulas)
print("\n======Informações da Base ======")
print(base_crm.info())

#Resumo Estatístico
print("\n======Resumo Estatistico======")
print(base_crm.describe())

#Cardinalidade (quantidade de valores únicos em cada uma das colunas)
print("\n======Cardinalidade (Valores únicos) ======")
print(base_crm.nunique())

#Visualização dos valores vazios
print("\n======Valores Vazios======")
print(base_crm.isnull().sum())

#Verificando os registros com campanhas vazias
print("\n====== Registros de campanhas vazias ======")
print(base_crm[base_crm.Campanha.isnull()])

#Verificando as oportunidades comerciais, com base nas campanhas
print("\n====== Oportunidades comerciais com base na campanha ======")
print(base_crm.groupby('Campanha')['Deals'].sum())

#Verificando as oportunidades comerciais com base nos canais
print("\n====== Oportunidades comerciais com base nos canais ======")
print(base_crm.groupby('Canal')['Deals'].sum())


#Verificando as oportunidades comerciais com base nos canais e campanhas
print("\n====== Oportunidades comerciais com base nos canais e campanhas ======")
print(base_crm.groupby(['Canal', 'Campanha'])['Deals'].sum())


#Atribuindo uma variável para os dados de campanha vazios
print("\n====== Campanhas vazias ======")
sem_campanha = base_crm[base_crm['Campanha'].isnull()]


#Realizando a contagem de dados vazios com base no canal
print("\n====== Contagem de dados vazios com base no canal ======")
print(sem_campanha['Canal'].value_counts(dropna=False))


#Considerando o impacto desses dados sobre a base em pontos percentuais
print("\n====== Impacto dos dados sem identificação sobre a base ======")
print(f"% dos deals: {sem_campanha['Deals'].sum()/base_crm['Deals'].sum():.1%}")

#Verificando dados duplicados
print("\n===== Verificação Linhas Duplicadas =======")
print('Linhas duplicadas:', base_crm.duplicated().sum())
print(base_crm['Canal'].unique())
print(base_crm['Campanha'].unique())



#Iniciando o processo de limpeza de dados
#Renomeando 
#Geração de uma cópia
base_crm_silver = base_crm.copy()

#Substituindo valores nulos para não identificados
base_crm_silver['Campanha'] = base_crm_silver['Campanha'].fillna('Não identificada')

#visualizando e confirmando alterações
print("\n====== Visualizando e confirmando alterações após atribuicão de campanha Não identificada ======")
print(base_crm_silver.groupby(['Campanha', 'Canal'])['Deals'].sum())



#Normalizando datas
#Verificando os formatos da coluna Data
#Exibindo o título
print("\n======= Formato de Data ======")

#Convertendo os dados para texto e removendo espaços
data_texto = base_crm['Data'].astype('string').str.strip()

#Substituindo qualquer digito de 0 a 9 por 9, com regex True, eu vou considerar o r'\d' como uma expressão regular, e não como uma transformação literal
padroes = data_texto.str.replace(r'\d', '9', regex=True)


#Exibição da contagem para cada tipo de formato
print("\n======= Contabilizando ocorrências por formato ======")
print(padroes.value_counts(dropna=False))


#Exibição da quantidade de formatos
print("\n======= Exibição da quantidade de formatos ======")
print('Quantidade de formatos', padroes.nunique())



#Formatando as datas
#Formato 1: 9999-99-99 99:99:99
formato_iso = pd.to_datetime(data_texto, format='%Y-%m-%d %H:%M:%S', errors='coerce')

#Formato 2: 99/99/9999 | errors=coerce converte um valor que não conseguiu converter para NaT (Not a Time)
formato_br = pd.to_datetime(data_texto, format='%d/%m/%Y', errors='coerce')

#Juntando os dois formatos
base_crm_silver['Data'] = formato_iso.fillna(formato_br)

#Validando a conversão
print("\n========Validação das datas=========")
falhas = base_crm_silver['Data'].isnull() & data_texto.notnull()
print("\nDatas não convertidas:", falhas.sum())
print(data_texto[falhas].unique())

#Conferindo se o dia e o mês não foram invertidos
#Diagnóstico dos meses

print("\n==== Aqui está a contagem de ocorrência por mês=====")
print(formato_iso.dt.to_period('M').value_counts().sort_index())
print(formato_br.dt.to_period('M').value_counts().sort_index())

print("\n==== Aqui está a verificação dos dias ISO =====")
#Diagnóstico dos dias
print("Maior dia no ISO:", formato_iso.dt.day.max())
print("Menor dia no ISO:", formato_iso.dt.day.min())


print("\n==== Aqui está a verificação dos dias BR =====")
print("Maior dia no BR:", formato_br.dt.day.max())
print("Menor dia no BR:", formato_br.dt.day.min())

#Conferindo se nenhum dado foi perdido 
print("Mesmas linhas:", len(base_crm) == len(base_crm_silver))
print("Mesmo total de deals:", base_crm['Deals'].sum() == base_crm_silver['Deals'].sum())


#Sinal de inversão: ISO só com dias até 12 e BR só com dias acima de 12
suspeita_inversao = (formato_iso.dt.day.max() <= 12) and (formato_br.dt.day.min() > 12)
print("suspeita de inversao:", suspeita_inversao)


#Padronizando textos
for coluna in ['Canal', 'Campanha']:
    base_crm_silver[coluna] = padronizar_texto(base_crm_silver[coluna])

#Campanhas que tinham só espaços viraram nulas na padronização: recebem o mesmo rótulo
base_crm_silver['Campanha'] = base_crm_silver['Campanha'].fillna('nao identificada')

#Validando a padronização (quantidade de valores únicos antes e depois)
print("\n====== Validação da padronização dos textos ======")
for coluna in ['Canal', 'Campanha']:
    print(f"{coluna}: {base_crm[coluna].nunique()} -> {base_crm_silver[coluna].nunique()} valores únicos")
    print(base_crm_silver[coluna].value_counts(dropna=False))

#Deletando dados duplicados
#print('\n=== Remoção de duplicatas=====')

#Visualizando todas as cópias antes de apagar
#duplicadas = base_crm_silver[base_crm_silver.duplicated(keep=False)]
#print(duplicadas.sort_values(list(base_crm_silver.columns)))

#Guardando os totais para medir o impacto
#linhas_antes = len(base_crm_silver)
#deals_antes = base_crm_silver['Deals'].sum()

#Apagando e mantendo a primeira ocorrencia
#base_crm_silver = base_crm_silver.drop_duplicates().reset_index(drop=True)

#Registrando o impacto
#print('Linhas removidas:', linhas_antes - len(base_crm_silver))
#print('Deals removidos:', deals_antes - base_crm_silver['Deals'].sum())

#Visualizando formato da base final
#linhas_apos = base_crm_silver.shape[0]
#colunas_apos = base_crm_silver.shape[1]
#print("\n====== Formato da base após tratamento =======")
#print(f'linhas: {linhas_apos}')
#print(f'Colunas: {colunas_apos}')

#Dados vazios
print('\n======== Dados vazios ========')
dados_vazios = base_crm_silver[
    base_crm_silver.isna().any(axis=1)
]
print(dados_vazios)

#Padronizando os nomes das colunas
base_crm_silver = base_crm_silver.rename(columns={
    'Data': 'data',
    'Canal': 'canal',
    'Campanha': 'campanha',
    'Deals': 'deals'
})
print(base_crm_silver.columns.to_list())

if falhas.sum() == 0 and not suspeita_inversao:
    os.makedirs('Silver', exist_ok=True)
    base_crm_silver.to_csv('Silver/base_crm_v1.csv', index=False, encoding='utf-8-sig')
    print('Base salva no Silver')
else:
    print('Base não salva: revisar o procedimento')


#Explicação:
# Após um diagnóstico geral da base de dados, foi identificado:
# 50 valores vazios na coluna 'Campanha'
# Datas em formato string e sem padronização unica
# Textos com a primeira letra capitalizada
# 488 valores duplicados, no entanto mantidos para verificação.


#Alterações realizadas:
# Houve a atribuição dos valores vazios, com a variável "Não identificada"
# As datas foram convertidas de string para formato de data, e o valores foram padronizados para um formato só
# Os textos passaram por padronizacao 
# Os valores duplicados foram mantidos por falta de informações suficientes para concluir, mas precisam ser verificados
# O arquivo foi exportado para a camada silver


