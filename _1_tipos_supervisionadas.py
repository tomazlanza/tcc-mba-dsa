#%%
######################################################
####### IMPORTAÇÃO
######################################################
import pandas as pd
import pyarrow as pa
import os
os.getcwd()

#%%
# Códigos e nomes das supervisionadas
df_codigo_cias = pd.read_csv(r".\Ses_cias.csv", sep=";", encoding="latin-1")
df_codigo_cias.info()
df_codigo_cias.head(10)

#%%
list_drop_columns = ['Cogrupo', 'Nogrupo']
df_codigo_cias.drop(columns=list_drop_columns, inplace=True)

df_codigo_cias.info()
print(f"\n\nN° de códigos únicos de entidades: {df_codigo_cias['Coenti'].unique().size}")

#%%
df_EAPC = pd.read_csv(r".\ses_quantprev_part.csv", sep = ";", encoding="latin-1")
df_seguradoras = pd.read_csv(r".\Ses_seguros.csv", sep = ";", encoding="latin-1")
df_resseg = pd.read_csv(r".\ses_valoresresmovgrupos.csv", sep = ";", encoding="latin-1")

df_EAPC.info()
df_seguradoras.info()
df_resseg.info()

#%%
dict_rename = {
  "COENTI": "coenti",
  "Coenti": "coenti", 
}
df_codigo_cias = df_codigo_cias.rename(columns=dict_rename)

#%%
######################################################
####### OBTENDO EAPC
######################################################
df_EAPC = df_EAPC.rename(columns=dict_rename)

print(f'df_EAPC["coenti"] tem: {df_EAPC["coenti"].unique().size} valores únicos de códigos de entidade')
print(f'df_EAPC["coenti"] tem: {df_EAPC["coenti"].size} linhas totais')

print("\n")
df_EAPC.head()
#%%

series_entidades_unicas_EAPC = df_EAPC["coenti"].drop_duplicates()
print(f"Códigos únicos EAPC: {series_entidades_unicas_EAPC.unique().size}")
print(f"Linhas totais EAPC: {series_entidades_unicas_EAPC["coenti"].size}")

df_entidades_unicas_EAPC = pd.merge(left=df_codigo_cias, right=series_entidades_unicas_EAPC, how="right", on="coenti")
df_entidades_unicas_EAPC["coenti"] = df_entidades_unicas_EAPC["coenti"].astype("str")

del series_entidades_unicas_EAPC
del df_EAPC

df_entidades_unicas_EAPC.head()

# %%
######################################################
####### OBTENDO SEGURADORAS
######################################################
df_seguradoras = df_seguradoras.rename(columns=dict_rename)
print(f'df_seguradoras["coenti"] tem: {df_seguradoras["coenti"].unique().size} valores únicos de códigos de entidade')
print(f'df_seguradoras["coenti"] tem: {df_seguradoras["coenti"].size} linhas totais')

#%%

series_entidades_unicas_seguradoras = df_seguradoras["coenti"].drop_duplicates()

#%%
df_entidades_unicas_seguradoras = pd.merge(left=df_codigo_cias, right=series_entidades_unicas_seguradoras, how="right", on="coenti")
df_entidades_unicas_seguradoras["coenti"] = df_entidades_unicas_seguradoras["coenti"].astype("str")

del series_entidades_unicas_seguradoras
del df_seguradoras

# %%
######################################################
####### OBTENDO RESSEGURADORAS
######################################################

df_resseg = df_resseg.rename(columns=dict_rename)
series_entidades_unicas_resseg = df_resseg["coenti"].drop_duplicates()

print(f'df_resseg["coenti"] tem: {df_resseg["coenti"].unique().size} valores únicos de códigos de entidade')
print(f'df_resseg["coenti"] tem: {df_resseg["coenti"].size} linhas totais')

df_entidades_unicas_resseg = pd.merge(left=df_codigo_cias, right=series_entidades_unicas_resseg, how="right", on="coenti")
df_entidades_unicas_resseg["coenti"] = df_entidades_unicas_resseg["coenti"].astype("str")

del series_entidades_unicas_resseg
del df_resseg

# %%

################################
######## TABELA DE FREQUÊNCIA
################################

list_EAPC = [len(df_entidades_unicas_EAPC['coenti'])]
list_Resseg = [len(df_entidades_unicas_resseg['coenti'])]
list_Seg = [len(df_entidades_unicas_seguradoras['coenti'])]

dict_tabela_tamanho_amostral = { 
  'EAPC': list_EAPC,
  'Resseguradoras': list_Resseg,
  'Seguradoras': list_Seg,
}

df_tamanho_amostral = pd.DataFrame(dict_tabela_tamanho_amostral, columns=dict_tabela_tamanho_amostral.keys())
list_ordem_colunas = ['EAPC', 'Seguradoras', 'Resseguradoras']
df_tamanho_amostral = df_tamanho_amostral[list_ordem_colunas]

df_tamanho_amostral["Total"] = int(df_tamanho_amostral.iloc[0,:].sum())
print(df_tamanho_amostral.head())

#%%