#%%
######################################################
####### IMPORTAÇÃO
######################################################
import pandas as pd
import pyarrow as pa
import numpy as np
import _1_tipos_supervisionadas
import importlib

#%%
importlib.reload(_1_tipos_supervisionadas)

#%%
from _1_tipos_supervisionadas import df_entidades_unicas_EAPC as   df_EAPC
from _1_tipos_supervisionadas import df_entidades_unicas_seguradoras as df_seguradoras
from _1_tipos_supervisionadas import df_entidades_unicas_resseg as df_resseg

#%%
df_balanco = pd.read_csv(r".\SES_Balanco.csv", sep=";")

#%%
df_balanco.info()
#%%
list_colunas_data_drop = ["seq", "quadro"]
df_balanco = df_balanco.drop(columns=list_colunas_data_drop)
df_balanco.info()

#%%
df_codigo_cias = pd.read_csv(r".\Ses_cias.csv", sep=";", encoding="latin-1")
df_campos = pd.read_csv(r".\Ses_campos.csv", sep = ";", encoding="latin-1")

# %%
######################################################
####### TRATAMENTO DE DATAS, VALORES E CÓDIGOS
######################################################

###########
#DATAS
###########
#selecionando somente anos 2017 a 2025 e liberando RAM
df_balanco["damesano"] = df_balanco["damesano"].astype("str")
df_balanco["ano"] = df_balanco["damesano"].str.slice(stop=4)
df_balanco["ano"] = df_balanco["ano"].astype("int64")

mask_ano_2017_a_2025 = (
    (df_balanco["ano"] >= 2017) &
    (df_balanco["ano"] <= 2025)
  )
df_balanco = df_balanco[mask_ano_2017_a_2025]
df_balanco.reset_index(inplace=True)
del mask_ano_2017_a_2025
df_balanco.info(memory_usage=True)
#%%
##terminando a apuração de datas
#%%
df_balanco["mes"] = df_balanco["damesano"].str.slice(start=-2)
df_balanco["ano"] = df_balanco["ano"].astype("str")

df_balanco["mes_ano"] = [str(ano) + "-" + mes + "-01" for mes, ano in zip(df_balanco["mes"], df_balanco["ano"])]
df_balanco["mes_ano"] = pd.to_datetime(df_balanco["mes_ano"])

list_colunas_data_drop = ["mes", "ano", "damesano"]
df_balanco = df_balanco.drop(list_colunas_data_drop, axis=1)

######################################################
####### SELECIONANDO DATAS PARA ANÁLISES
######################################################

list_meses_fim_exercicio = pd.date_range(start="2017-12-31", end="2025-12-31", freq="12ME", inclusive="both")
list_meses_fim_exercicio = list(pd.to_datetime(list_meses_fim_exercicio.to_numpy().astype('datetime64[M]')))

mask_meses_fim_exercicio = df_balanco["mes_ano"].isin(list_meses_fim_exercicio)
df_balanco = df_balanco[mask_meses_fim_exercicio]


#%%
###########
#VALOR
###########
df_balanco["valor_dot"] = df_balanco["valor"].str.replace({",":"."}, regex=False)
df_balanco["valor"] = df_balanco["valor_dot"].astype("float")
df_balanco = df_balanco.drop(["valor_dot"], axis=1)

#%%

###########
#CÓDIGO
###########
df_balanco["coenti"] = df_balanco["coenti"].astype("str")
df_balanco["cmpid"] = df_balanco["cmpid"].astype("str")

dict_rename_codigo_e_campo = {
    "Coenti": "coenti", 
    "nuitem": "cmpid", 
    "Noenti": "noenti",
  }

df_codigo_cias = df_codigo_cias.rename(columns=dict_rename_codigo_e_campo)
df_codigo_cias["coenti"] = df_codigo_cias["coenti"].astype("str")

df_campos = df_campos.rename(columns=dict_rename_codigo_e_campo)
df_campos["cmpid"] = df_campos["cmpid"].astype("str")
# %%
######################################################
####### MERGES
######################################################

#merge nomes companhias
df_balanco = pd.merge(left=df_balanco, right=df_codigo_cias, how="left", on="coenti")
list_colunas_drop = ["Cogrupo", "Nogrupo"]
df_balanco = df_balanco.drop(columns=list_colunas_drop)

#merge nomes campos
df_balanco = pd.merge(left=df_balanco, right=df_campos, how="left", on="cmpid")
list_colunas_drop = ["inivigencia", "fimvigencia", "mercado", "nuquad"]
df_balanco = df_balanco.drop(columns=list_colunas_drop)

#%%
######################################################
####### SELECIONANDO FIRMAS 
######################################################

list_companhias_analise = list(df_EAPC["coenti"].unique())

for companhia in df_seguradoras["coenti"].unique():
  list_companhias_analise.append(companhia)
for companhia in df_resseg["coenti"].unique():
  list_companhias_analise.append(companhia)

mask_companhias = (df_balanco["coenti"].isin(list_companhias_analise))

df_balanco_analise = df_balanco[mask_companhias]

## categorizando firmas

df_balanco_analise["tipo_supervisionada"] = np.nan
df_balanco_analise["tipo_supervisionada"] = df_balanco_analise["tipo_supervisionada"].astype("str")

# atribuir categorias
df_balanco_analise.loc[
    df_balanco_analise["coenti"].isin(df_EAPC["coenti"]),
    "tipo_supervisionada"
] = "EAPC"

df_balanco_analise.loc[
    df_balanco_analise["coenti"].isin(df_seguradoras["coenti"]),
    "tipo_supervisionada"
] = "Seguradora"

df_balanco_analise.loc[
    df_balanco_analise["coenti"].isin(df_resseg["coenti"]),
    "tipo_supervisionada"
] = "Resseguradora"


#%%
str_consorcio_dvpat_drop = "3093"
df_balanco_analise = df_balanco_analise.loc[df_balanco_analise["coenti"]!=str_consorcio_dvpat_drop, :]

df_balanco_analise[df_balanco_analise["coenti"]!=str_consorcio_dvpat_drop].value_counts()

# %%
