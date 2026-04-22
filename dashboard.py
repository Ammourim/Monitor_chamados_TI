import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sea
import locale

# Configuração da página do Streamlit
st.set_page_config(page_title="Monitor de Chamados CPD", layout="wide")

# 1. CARREGAMENTO DOS DADOS
df = pd.read_csv('ORDEM DE SERVIÇO - HJMO.csv', sep=';', encoding='utf-8')
df = df[['DATA','SETOR','QUAL SETOR DA OCORRÊNCIA?', 'DATA DE RESOLUÇÃO']]
df = df.rename(columns={'QUAL SETOR DA OCORRÊNCIA?':'SETOR_OCORRENCIA', 'DATA DE RESOLUÇÃO':'DATA_RESOLUCAO'})

# 2. FILTRAGEM INICIAL (APENAS TI) E LIMPEZA
df_ti = df[df['SETOR'] == 'TECNOLOGIA DA INFORMAÇÃO/CPD'].copy()

# Conversão de datas
df_ti[['DATA','DATA_RESOLUCAO']] = df_ti[['DATA','DATA_RESOLUCAO']].apply(
    pd.to_datetime, format='mixed', dayfirst=True, errors='coerce'
)

# Remoção de nulos
df_ti = df_ti.dropna(subset=['DATA', 'DATA_RESOLUCAO'])

# 3. EXTRAÇÃO DE NOVAS COLUNAS
df_ti['HORA'] = df_ti['DATA'].dt.hour
df_ti['DIA_SEMANA'] = df_ti['DATA'].dt.day_name() # Extrai em inglês por padrão

# Tradução manual e à prova de falhas para o servidor da nuvem
traducao_dias = {
    'Monday': 'Segunda-feira',
    'Tuesday': 'Terça-feira',
    'Wednesday': 'Quarta-feira',
    'Thursday': 'Quinta-feira',
    'Friday': 'Sexta-feira',
    'Saturday': 'Sábado',
    'Sunday': 'Domingo'
}
df_ti['DIA_SEMANA'] = df_ti['DIA_SEMANA'].map(traducao_dias)

# 4. PADRONIZAÇÃO E AGRUPAMENTO (MACRO-SETORES)
df_ti['SETOR_OCORRENCIA'] = df_ti['SETOR_OCORRENCIA'].str.strip().str.upper()

mapeamento_macro = {
    # GRUPO Pediatria
    'CLINICA PEDIATRICA': 'Pediatria', 'CLINCA PEDRIATRICA': 'Pediatria', '2º ANDAR CLÍNICA PEDIÁTRICA': 'Pediatria',
    '2 ANDAR PEDRIATRIA': 'Pediatria', 'CLINICA P': 'Pediatria', 'CLINICA PED': 'Pediatria', 'CLINICA PEDIATRA': 'Pediatria',
    'CLINICA PEDIATRICA SIRAG': 'Pediatria', 'CLÍNICA': 'Pediatria', 'CLÍNICA PED': 'Pediatria', 'CLÍNICA PEDIATRICA': 'Pediatria',
    'CLÍNICA PEDIÁTRICA': 'Pediatria', 'COLINA PEDIÁTRICA': 'Pediatria', 'ENFERMARIA PED': 'Pediatria', 'ENFERMARIA PEDIATRICA': 'Pediatria',
    'ENFERMARIA PEDIÁTRICA': 'Pediatria', 'ENFERMARIA PEDIÁTRICA E SUPERVISÃO': 'Pediatria', 'ENFERMARIA PEDIÁTRICA SIRAG': 'Pediatria',
    'ENFERMERIA PEDIATRICA': 'Pediatria', 'PEDRIATRIA': 'Pediatria', 'CL. PEDIÁTRICA': 'Pediatria', 'ENF PED. NOVA': 'Pediatria',
    'CLINICA PEDI': 'Pediatria', 'CLÍNICA PEDIATRA': 'Pediatria', 'CLÍNICA Pediatria': 'Pediatria', ' CLINICA PEDIATRICA': 'Pediatria',

    # GRUPO Emergência e Triagem
    'EMERGENCIA GERAL': 'Emergência e Triagem', 'EMERGENCIA OBSTETRICA': 'Emergência e Triagem', 'EMERGENCIA PEDIATRICA': 'Emergência e Triagem',
    'EMERGENCIA PEDIATRICA/ OBSTETRICA': 'Emergência e Triagem', 'EMERGÊNCIA PEDIÁTRICA': 'Emergência e Triagem', 'SALA DO TRAUMA': 'Emergência e Triagem',
    'SALA TRAUMA': 'Emergência e Triagem', 'SALA VERMELHA': 'Emergência e Triagem', 'SETOR DE TRAUMA': 'Emergência e Triagem',
    'TRAUMA': 'Emergência e Triagem', 'TRAUMATOLOGIA': 'Emergência e Triagem', 'CLASSIFICAÇÃO': 'Emergência e Triagem',
    'CLASSIFICAÇÃO DE RISCO': 'Emergência e Triagem', 'TRIAGEM': 'Emergência e Triagem', 'TRIAGEM OBSTÉTRICA': 'Emergência e Triagem',
    'ACCR': 'Emergência e Triagem', 'RECEPÇÃO': 'Emergência e Triagem', 'RECEPÇÃO (ESPECIFIQUE)': 'Emergência e Triagem', 'TRIAGEM OBSTÉTRICA': 'Emergência e Triagem',

    # GRUPO Maternidade e UTI Neo
    'ALOJAMENTO': 'Maternidade e UTI Neo', 'ALOJAMENTO CONJUNTO': 'Maternidade e UTI Neo', 'BERÇAREO': 'Maternidade e UTI Neo',
    'BERÇARIO': 'Maternidade e UTI Neo', 'BEÇARIO': 'Maternidade e UTI Neo', 'BERÇÁRIO': 'Maternidade e UTI Neo',
    'MATERNIDADE': 'Maternidade e UTI Neo', 'MATERNIDADE PRE PARTO': 'Maternidade e UTI Neo', 'MATERNIDADE PRÉ PARTO': 'Maternidade e UTI Neo',
    'MATERNIDADE PRÉ-PARTO': 'Maternidade e UTI Neo', 'SALA DE PARTO': 'Maternidade e UTI Neo', 'SALA DDE PARTO': 'Maternidade e UTI Neo',
    'SALA DE PARTO 3º ANDAR': 'Maternidade e UTI Neo', 'SALA DE PARTOM': 'Maternidade e UTI Neo', 'UCI NEO': 'Maternidade e UTI Neo',
    'UTI NEO': 'Maternidade e UTI Neo', 'SALA PRÉ-PARTO': 'Maternidade e UTI Neo', 'SALA DE PARTO': 'Maternidade e UTI Neo',

    # GRUPO Administrativo e Gestão
    'RH': 'Administrativo e Gestão', 'DEPARTAMENTO PESSOAL': 'Administrativo e Gestão', 'FINANCEIRO': 'Administrativo e Gestão',
    'DIREÇÃO': 'Administrativo e Gestão', 'DIRETORIA MÉDICA': 'Administrativo e Gestão', 'QUALIDADE': 'Administrativo e Gestão',
    'AUDITORIA': 'Administrativo e Gestão', 'OUVIDORIA/QUALIDADE': 'Administrativo e Gestão', 'SAME': 'Administrativo e Gestão',
    'SCIH': 'Administrativo e Gestão', 'COORD DE ENFERMAGEM': 'Administrativo e Gestão', 'SUPERVISÃO': 'Administrativo e Gestão',
    'ASSESSORIA TÉCNICA': 'Administrativo e Gestão', 'CONTAS MÉDICAS': 'Administrativo e Gestão', 'OUVIDORIA': 'Administrativo e Gestão',

    # Exames e Infraestrutura
    'RAIO-X': 'Exames e Infraestrutura', 'RADIOLOGIA': 'Exames e Infraestrutura', 'RX': 'Exames e Infraestrutura',
    'MANUTENÇÃO': 'Exames e Infraestrutura', 'NUTRIÇÃO': 'Exames e Infraestrutura', 'COZINHA': 'Exames e Infraestrutura',
    'AMBULATÓRIO': 'Exames e Infraestrutura', 'ALMOXARIFADO': 'Exames e Infraestrutura', 'LABORATORIO': 'Exames e Infraestrutura',
    'FARMACIA': 'Exames e Infraestrutura', 'ENGENHARIA CLÍNICA': 'Exames e Infraestrutura', 'BLOCO CIRÚRGICO': 'Exames e Infraestrutura'
}

# Tradução forçada: Qualquer nome que não esteja no mapa vira "DIVERSOS / OUTROS"
df_ti['SETOR_OCORRENCIA'] = df_ti['SETOR_OCORRENCIA'].map(mapeamento_macro).fillna('Outros')

# 5. ESTRUTURA DO DASHBOARD (STREAMLIT)
st.title('Monitor de Chamados TI')

# Filtros na Barra Lateral
st.sidebar.header("Filtros")

# 1. Limpeza rigorosa: pega os valores únicos, remove nulos e ignora textos vazios que causam bugs na interface
setores_unicos = df_ti['SETOR_OCORRENCIA'].dropna().unique().tolist()
macro_setores = sorted([str(setor) for setor in setores_unicos if str(setor).strip() != ''])

# 2. Monta a lista oficial
lista_opcoes = ['Todos os Setores'] + macro_setores

# 3. Trava o Streamlit para não "perder" a primeira opção usando explícitamente options e index=0
setor_selecionado = st.sidebar.selectbox(
    "Escolha o Setor", 
    options=lista_opcoes, 
    index=0
)

# Lógica do Filtro Reativo
if setor_selecionado == 'Todos os Setores':
    df_filtrado = df_ti
else:
    df_filtrado = df_ti[df_ti['SETOR_OCORRENCIA'] == setor_selecionado]

# 6. CÁLCULOS E VISUALIZAÇÃO
ordem_dias = ['Segunda-feira','Terça-feira','Quarta-feira','Quinta-feira','Sexta-feira','Sábado','Domingo']

if not df_filtrado.empty:
    contagem_dias = df_filtrado.groupby('DIA_SEMANA')['DATA'].count().reindex(ordem_dias)
    matriz_pico = df_filtrado.groupby(['DIA_SEMANA','HORA'])['DATA'].count().unstack(fill_value=0).reindex(ordem_dias)
    
    # Métricas
    dia_pico = contagem_dias.idxmax()
    dias_unicos = df_filtrado['DATA'].dt.date.nunique()
    media_diaria = int(len(df_filtrado) / dias_unicos) if dias_unicos > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Chamados", len(df_filtrado))
    col2.metric("Dia de Pico", dia_pico) 
    col3.metric("Média/Dia", media_diaria)

    st.subheader(f"Volume de Chamados: {setor_selecionado}")
    tabela_visual = contagem_dias.reset_index()
    tabela_visual.columns = ['Dia da Semana', 'Quantidade']
    st.dataframe(tabela_visual, hide_index=True, use_container_width=True)

    st.subheader("Análise de Horários de Pico")
    if matriz_pico.sum().sum() > 0:
        hora_pico = matriz_pico.sum(axis=0).idxmax()
        st.info(f"💡 **Insight Gerencial:** Para o grupo **{setor_selecionado}**, o pico de chamados ocorre às **{hora_pico}h**.")

        plt.figure(figsize=(12, 6))
        sea.heatmap(matriz_pico, cmap='Reds', annot=True, fmt='g')
        plt.title(f'Distribuição Horária - {setor_selecionado}')
        plt.xlabel('Hora do dia')
        plt.ylabel('Dia da semana')
        st.pyplot(plt.gcf())
