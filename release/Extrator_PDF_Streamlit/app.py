from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.pdf_parser import dataframe_to_csv_bytes, extract_records_from_pdf


st.set_page_config(
    page_title="Extrator PDF de Competência e CNPJ",
    page_icon="📄",
    layout="wide",
)


st.title("Extrator inteligente de PDF para CSV")
st.caption(
    "Importe um PDF com os dados de competência e empresas, visualize a tabela na tela e baixe o CSV gerado."
)

SAMPLE_PDF = Path(__file__).resolve().parent / "Rubrica_88081039000121_14052024_110404.PDF"

with st.sidebar:
    st.header("Parâmetros de cálculo")
    st.markdown("""
    **Cálculos automáticos (extraídos do PDF):**
    - **Calculo_A** = Empresa_Empregados ÷ 20%
    - **Calculo_B_percentual** = (RAT ÷ Calculo_A) × 100
    - **Calculo_C_percentual** = (Outras_Entidades ÷ Calculo_A) × 100
    """)
    st.info(
        "Todos os cálculos são extraídos automaticamente dos dados do PDF."
    )
    st.divider()
    use_sample = False
    if SAMPLE_PDF.exists():
        use_sample = st.button("Usar PDF de exemplo", use_container_width=True)
        st.caption(f"Arquivo de exemplo: {SAMPLE_PDF.name}")
    else:
        st.caption("PDF de exemplo não encontrado na pasta do projeto.")

uploaded_files = st.file_uploader("Selecione um ou mais arquivos PDF", type=["pdf"], accept_multiple_files=True)


def _apply_calculations(df: pd.DataFrame) -> pd.DataFrame:
    """Todos os cálculos já vêm do PDF. Apenas retorna o DataFrame."""
    return df


def _format_dataframe_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """Formata o DataFrame para exibição na tabela (sem alterar valores originais)"""
    display_df = df.copy()
    
    # Colunas que devem ser formatadas como moeda
    money_columns = [
        "Empresa_Empregados", "RAT", "Outras_Entidades", "Calculo_A"
    ]
    
    # Formata como moeda brasileira
    for col in money_columns:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(
                lambda x: f"R$ {x:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
                if pd.notna(x) else "R$ 0,00"
            )
    
    # Formata FPAS e OUTRAS_ENT como números inteiros
    for col in ["FPAS", "OUTRAS_ENT"]:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(
                lambda x: f"{int(x):,.0f}".replace(",", ".")
                if pd.notna(x) else "0"
            )
    
    # Formata percentuais
    for col in ["Calculo_B_percentual", "Calculo_C_percentual"]:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(
                lambda x: f"{x:.2f}%".replace(".", ",")
                if pd.notna(x) else "0,00%"
            )
    
    return display_df


# Determina qual PDF carregar
pdf_list = []
source_names = []

if uploaded_files:
    for uploaded_file in uploaded_files:
        pdf_list.append(uploaded_file.getvalue())
        source_names.append(uploaded_file.name)
elif use_sample and SAMPLE_PDF.exists():
    pdf_list.append(SAMPLE_PDF.read_bytes())
    source_names.append(SAMPLE_PDF.name)

pdf_bytes = pdf_list[0] if pdf_list else None
source_name = ", ".join(source_names) if source_names else ""

if pdf_bytes is None:
    st.info("Envie um ou mais PDFs para iniciar a extração ou use o PDF de exemplo.")
    st.markdown(
        """
        ### Formato esperado
        O sistema procura por blocos com os campos:
        - COMP
        - INSCRIÇÃO
        - FPAS
        - OUTRAS ENT
        - EMPRESA Empregados/Avulsos
        - RAT
        - OUTRAS ENTIDADES

        ### Saída gerada
        - Tabela consolidada na tela
        - Arquivo CSV com separador `;`
        - Colunas calculadas conforme o modelo informado
        """
    )
else:
    # Processa um ou mais PDFs
    if use_sample and not uploaded_files:
        st.success("PDF de exemplo carregado com sucesso.")
    elif uploaded_files:
        st.success(f"{len(uploaded_files)} arquivo(s) carregado(s).")
    
    dfs = []
    for pdf_data in pdf_list:
        df = extract_records_from_pdf(pdf_data)
        if not df.empty:
            dfs.append(df)
    
    if dfs:
        # Combina todos os dataframes
        df_combined = pd.concat(dfs, ignore_index=True)
        # Renumera a coluna D
        df_combined["D"] = range(1, len(df_combined) + 1)
        df_combined = _apply_calculations(df_combined)
    else:
        df_combined = pd.DataFrame()
    
    if df_combined.empty:
        st.error("Nenhum registro foi identificado nos PDFs enviados.")
        st.write(
            "Verifique se os PDFs contêm texto selecionável e se os campos estão no formato esperado."
        )
    else:
        st.success(f"{len(df_combined)} registro(s) encontrado(s) em {len(source_names)} arquivo(s).")

        col1, col2, col3 = st.columns(3)
        col1.metric("Registros", len(df_combined))
        col2.metric("Competências", df_combined["Competencia"].nunique())
        col3.metric("CNPJs", df_combined["CNPJ"].nunique())

        st.subheader("📊 Tabela extraída")
        display_df = _format_dataframe_for_display(df_combined)
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Visualização detalhada dos cálculos
        st.subheader("🧮 Fórmula dos cálculos")
        
        st.markdown("**Calculo_A: Empresa_Empregados ÷ 20%**")
        st.code("Empresa_Empregados ÷ 0,20  (ou × 5)", language="text")
        exemplo_a = df_combined["Empresa_Empregados"].iloc[0] if not df_combined.empty else 1.0
        resultado_a = round(exemplo_a / 0.20, 2)
        st.caption(f"Exemplo: R$ {exemplo_a:,.2f} ÷ 0,20 = R$ {resultado_a:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
        
        st.markdown("**Calculo_B_percentual: (RAT ÷ Calculo_A) × 100**")
        st.code("(RAT ÷ Calculo_A) × 100", language="text")
        exemplo_rat = df_combined["RAT"].iloc[0] if not df_combined.empty else 1.0
        resultado_b = (exemplo_rat / resultado_a * 100) if resultado_a > 0 else 0.0
        st.caption(f"Exemplo: (R$ {exemplo_rat:,.2f} ÷ R$ {resultado_a:,.2f}) × 100 = {resultado_b:.2f}%".replace(",", "_").replace(".", ",").replace("_", "."))
        
        st.markdown("**Calculo_C_percentual: (Outras_Entidades ÷ Calculo_A) × 100**")
        st.code("(Outras_Entidades ÷ Calculo_A) × 100", language="text")
        exemplo_oe = df_combined["Outras_Entidades"].iloc[0] if not df_combined.empty else 1.0
        resultado_c = (exemplo_oe / resultado_a * 100) if resultado_a > 0 else 0.0
        st.caption(f"Exemplo: (R$ {exemplo_oe:,.2f} ÷ R$ {resultado_a:,.2f}) × 100 = {resultado_c:.2f}%".replace(",", "_").replace(".", ",").replace("_", "."))
        
        # Resumo com histórico dos cálculos
        st.subheader("📋 Resumo dos parâmetros utilizados")
        resumo = pd.DataFrame(
            {
                "Parâmetro": ["Calculo_A", "Calculo_B_percentual", "Calculo_C_percentual"],
                "Fórmula / Valor": ["Empresa_Empregados ÷ 20%", "(RAT ÷ Calculo_A) × 100", "(Outras_Entidades ÷ Calculo_A) × 100"],
            }
        )
        st.table(resumo)
        
        # Amostra de 5 registros com cálculos detalhados
        st.subheader("🔍 Detalhe dos 5 primeiros registros")
        amostra_size = min(5, len(df_combined))
        amostra = df_combined.iloc[:amostra_size].copy()
        
        for idx, row in amostra.iterrows():
            with st.expander(f"Registro {row['D']}: {row['Competencia']} | {row['CNPJ']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Empresa_Empregados:** R$ {row['Empresa_Empregados']:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
                    st.write(f"**FPAS:** {int(row['FPAS']):,}".replace(",", "."))
                    st.write(f"**RAT:** R$ {row['RAT']:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
                    st.write(f"**Outras_Entidades:** R$ {row['Outras_Entidades']:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
                with col2:
                    calculo_a_result = row['Empresa_Empregados'] / 0.20
                    calculo_b_result = (row['RAT'] / calculo_a_result * 100) if calculo_a_result > 0 else 0
                    calculo_c_result = (row['Outras_Entidades'] / calculo_a_result * 100) if calculo_a_result > 0 else 0
                    st.write(f"**Calculo_A:** R$ {row['Empresa_Empregados']:,.2f} ÷ 0,20 = **R$ {calculo_a_result:,.2f}**".replace(",", "_").replace(".", ",").replace("_", "."))
                    st.write(f"**Calculo_B_percentual:** (R$ {row['RAT']:,.2f} ÷ R$ {calculo_a_result:,.2f}) × 100 = **{calculo_b_result:.2f}%**".replace(",", "_").replace(".", ",").replace("_", "."))
                    st.write(f"**Calculo_C_percentual:** (R$ {row['Outras_Entidades']:,.2f} ÷ R$ {calculo_a_result:,.2f}) × 100 = **{calculo_c_result:.2f}%**".replace(",", "_").replace(".", ",").replace("_", "."))

        csv_bytes = dataframe_to_csv_bytes(df_combined)
        st.download_button(
            label="Baixar CSV consolidado",
            data=csv_bytes,
            file_name=f"extracao_consolidada_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )

        st.subheader("📄 Prévia do CSV")
        st.code(csv_bytes.decode("utf-8-sig"), language="csv")
