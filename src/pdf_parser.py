from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from io import BytesIO
from typing import List, Optional

import pandas as pd
import pdfplumber


RECORD_COLUMNS = [
    "D",
    "Competencia",
    "CNPJ",
    "FPAS",
    "OUTRAS_ENT",
    "Empresa_Empregados",
    "RAT",
    "Outras_Entidades",
    "Calculo_A",
    "Calculo_B_percentual",
    "Calculo_C_percentual",
]


@dataclass
class EmpresaRegistro:
    competencia: str
    cnpj: str
    fpas: Optional[int]
    outras_ent: Optional[int]
    empresa_empregados: Optional[float]
    rat: Optional[float]
    outras_entidades: Optional[float]


def _strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def _normalize_text(text: str) -> str:
    text = _strip_accents(text).upper()
    text = text.replace("\xa0", " ")
    text = re.sub(r"[\t\r\f]+", " ", text)
    text = re.sub(r"[ ]+", " ", text)
    return text


def _parse_number(value: str | None) -> Optional[float]:
    if not value:
        return None
    cleaned = value.strip()
    cleaned = re.sub(r"[^0-9,.-]", "", cleaned)
    if not cleaned:
        return None
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_int(value: str | None) -> Optional[int]:
    number = _parse_number(value)
    if number is None:
        return None
    return int(number)


def _format_cnpj(raw: str | None) -> str:
    if not raw:
        return ""
    digits = re.sub(r"\D", "", raw)
    if len(digits) != 14:
        return raw.strip()
    return f"{digits[0:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:14]}"


def _extract_pages_text(pdf_bytes: bytes) -> str:
    parts: List[str] = []
    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text(layout=True) or page.extract_text() or ""
            if text.strip():
                parts.append(text)
    return "\n".join(parts)


def _search(pattern: str, text: str) -> Optional[str]:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()
    return None


def _split_record_blocks(text: str) -> List[str]:
    normalized = _normalize_text(text)
    if not normalized.strip():
        return []

    matches = list(re.finditer(r"(?im)^\s*EMPRESA\s*:\s*.*$", normalized))
    if matches:
        blocks: List[str] = []
        for index, match in enumerate(matches):
            start = match.start()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(normalized)
            block = normalized[start:end].strip()
            if block:
                blocks.append(block)
        return blocks

    chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n+", normalized) if chunk.strip()]
    return chunks or [normalized]


def _parse_chunk(chunk: str) -> Optional[EmpresaRegistro]:
    competencia = _search(r"COMP\s*[:\-]?\s*(\d{2}/\d{4})", chunk)
    cnpj = _search(r"(?:INSCRICAO|INSCRIÇÃO|CNPJ)\s*[:\-]?\s*([0-9][0-9\.\-/ ]*[0-9])", chunk)
    fpas = _search(r"\bFPAS\s*[:\-]?\s*(\d+)\b", chunk)
    outras_ent = _search(r"OUTRAS\s+ENT\s*[:\-]?\s*(\d+)\b", chunk)
    
    empresa_markers = list(re.finditer(r"\bEMPRESA\b", chunk, re.IGNORECASE))
    empresa = None
    rat = None
    outras_entidades = None

    if empresa_markers:
        tail = chunk[empresa_markers[-1].end():]

        empresa_match = re.search(r"EMPREGADOS/AVULSOS\s+([0-9\.,]+)", tail, re.IGNORECASE)
        if empresa_match:
            empresa = empresa_match.group(1)

        rat_match = re.search(r"\bRAT\b\s+([0-9\.,]+)", tail, re.IGNORECASE)
        if rat_match:
            rat = rat_match.group(1)

        outras_entidades_match = re.search(r"OUTRAS\s+ENTIDADES\s+([0-9\.,]+)", tail, re.IGNORECASE)
        if not outras_entidades_match:
            outras_entidades_match = re.search(
                r"VALOR\s+A\s+RECOLHER\s*-\s*OUTRAS\s+ENTIDADES\s+([0-9\.,]+)",
                tail,
                re.IGNORECASE,
            )
        if outras_entidades_match:
            outras_entidades = outras_entidades_match.group(1)

    if not competencia and not cnpj:
        return None

    return EmpresaRegistro(
        competencia=competencia or "",
        cnpj=_format_cnpj(cnpj),
        fpas=_parse_int(fpas),
        outras_ent=_parse_int(outras_ent),
        empresa_empregados=_parse_number(empresa),
        rat=_parse_number(rat),
        outras_entidades=_parse_number(outras_entidades),
    )


def extract_records_from_pdf(pdf_bytes: bytes) -> pd.DataFrame:
    text = _extract_pages_text(pdf_bytes)
    if not text.strip():
        return pd.DataFrame(columns=RECORD_COLUMNS)

    registros: List[EmpresaRegistro] = []
    for chunk in _split_record_blocks(text):
        registro = _parse_chunk(chunk)
        if registro:
            registros.append(registro)

    if not registros:
        return pd.DataFrame(columns=RECORD_COLUMNS)

    linhas = []
    for idx, registro in enumerate(registros, start=1):
        empresa = registro.empresa_empregados or 0.0
        rat = registro.rat or 0.0
        outras_entidades = registro.outras_entidades or 0.0
        
        # Calculo_A = Empresa_Empregados / 20% (ou × 5)
        calculo_a = empresa / 0.20 if empresa > 0 else 0.0
        
        # Calculo_B_percentual = (RAT / Calculo_A) × 100
        calculo_b = (rat / calculo_a * 100) if calculo_a > 0 else 0.0
        
        # Calculo_C_percentual = (OUTRAS_ENTIDADES / Calculo_A) × 100
        calculo_c = (outras_entidades / calculo_a * 100) if calculo_a > 0 else 0.0
        
        linhas.append(
            {
                "D": idx,
                "Competencia": registro.competencia,
                "CNPJ": registro.cnpj,
                "FPAS": registro.fpas,
                "OUTRAS_ENT": registro.outras_ent,
                "Empresa_Empregados": empresa,
                "RAT": rat,
                "Outras_Entidades": outras_entidades,
                "Calculo_A": round(calculo_a, 2),
                "Calculo_B_percentual": round(calculo_b, 2),
                "Calculo_C_percentual": round(calculo_c, 2),
            }
        )

    return pd.DataFrame(linhas, columns=RECORD_COLUMNS)


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Converte o DataFrame para CSV com formatação de moeda em reais"""
    csv_df = df.copy()
    
    # Colunas que devem ser formatadas como moeda
    money_columns = [
        "Empresa_Empregados", "RAT", "Outras_Entidades", "Calculo_A"
    ]
    
    # Formata como moeda brasileira (com dois decimais)
    for col in money_columns:
        if col in csv_df.columns:
            csv_df[col] = csv_df[col].apply(
                lambda x: f"R$ {x:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
                if pd.notna(x) else "R$ 0,00"
            )
    
    # Formata FPAS e OUTRAS_ENT como números inteiros com separador de milhar
    for col in ["FPAS", "OUTRAS_ENT"]:
        if col in csv_df.columns:
            csv_df[col] = csv_df[col].apply(
                lambda x: f"{int(x):,.0f}".replace(",", ".")
                if pd.notna(x) else "0"
            )
    
    # Formata percentuais com vírgula
    for col in ["Calculo_B_percentual", "Calculo_C_percentual"]:
        if col in csv_df.columns:
            csv_df[col] = csv_df[col].apply(
                lambda x: f"{x:.2f}%".replace(".", ",")
                if pd.notna(x) else "0,00%"
            )
    
    return csv_df.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
