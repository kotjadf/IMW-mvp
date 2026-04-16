"""Utilities to import fund products from .docx tables into Product entities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Dict, List, Optional

from docx import Document
from sqlalchemy.orm import Session

from models import Product


@dataclass
class ImportStats:
    total_rows: int = 0
    imported_rows: int = 0
    skipped_rows: int = 0


def _normalize_header(value: str) -> str:
    text = (value or "").strip().lower()
    text = text.replace("ё", "е")
    text = re.sub(r"\s+", " ", text)
    return text


def _to_float(value: str) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    text = text.replace(" ", "").replace("%", "").replace(",", ".")
    text = re.sub(r"[^0-9.\-]", "", text)
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _to_int(value: str) -> Optional[int]:
    number = _to_float(value)
    if number is None:
        return None
    return int(round(number))


def _map_headers(headers: List[str]) -> Dict[int, str]:
    mapping: Dict[int, str] = {}

    for index, raw_header in enumerate(headers):
        header = _normalize_header(raw_header)
        if not header:
            continue

        if any(k in header for k in ["код", "тикер", "isin", "code", "id"]):
            mapping[index] = "product_code"
        elif any(k in header for k in ["назв", "продукт", "fund name", "product name", "strategy"]):
            mapping[index] = "name"
        elif any(k in header for k in ["провайдер", "управля", "эмитент", "provider", "manager"]):
            mapping[index] = "provider"
        elif any(k in header for k in ["катег", "класс", "тип", "category", "class", "type"]):
            mapping[index] = "category"
        elif any(k in header for k in ["валют", "currency", "ccy"]):
            mapping[index] = "currency"
        elif any(k in header for k in ["риск", "risk", "коэфф", "coefficient", "coef"]):
            mapping[index] = "risk_coefficient"
        elif any(k in header for k in ["мин", "вход", "minimum", "entry", "investment"]):
            mapping[index] = "min_investment"
        elif any(k in header for k in ["доход", "return", "yield"]):
            mapping[index] = "expected_return"
        elif any(k in header for k in ["ликвид", "liquidity"]):
            mapping[index] = "liquidity"
        elif any(k in header for k in ["горизонт", "horizon", "month", "мес"]):
            mapping[index] = "horizon_months"

    return mapping


def _row_to_product_payload(row_values: List[str], col_mapping: Dict[int, str]) -> Dict:
    payload: Dict = {}
    for idx, target in col_mapping.items():
        if idx >= len(row_values):
            continue
        payload[target] = (row_values[idx] or "").strip()

    # Type conversions
    if "risk_coefficient" in payload:
        payload["risk_coefficient"] = _to_float(payload.get("risk_coefficient"))
    if "min_investment" in payload:
        payload["min_investment"] = _to_float(payload.get("min_investment"))
    if "horizon_months" in payload:
        payload["horizon_months"] = _to_int(payload.get("horizon_months"))

    return payload


def import_products_from_docx(docx_path: str, db: Session, truncate_existing: bool = False) -> ImportStats:
    path = Path(docx_path)
    if not path.exists() or path.suffix.lower() != ".docx":
        raise ValueError(f"DOCX file not found: {docx_path}")

    document = Document(str(path))
    if not document.tables:
        raise ValueError("No tables found in DOCX")

    if truncate_existing:
        db.query(Product).delete()
        db.commit()

    stats = ImportStats()

    for table in document.tables:
        if len(table.rows) < 2:
            continue

        headers = [cell.text.strip() for cell in table.rows[0].cells]
        col_mapping = _map_headers(headers)

        for row_index, row in enumerate(table.rows[1:], start=1):
            row_values = [cell.text.strip() for cell in row.cells]
            if not any(row_values):
                continue

            stats.total_rows += 1

            payload = _row_to_product_payload(row_values, col_mapping)
            product_name = payload.get("name") or (row_values[1] if len(row_values) > 1 else row_values[0])
            product_name = (product_name or "").strip()

            if not product_name:
                stats.skipped_rows += 1
                continue

            product = Product(
                product_code=(payload.get("product_code") or None),
                name=product_name,
                provider=(payload.get("provider") or None),
                category=(payload.get("category") or None),
                currency=(payload.get("currency") or None),
                risk_coefficient=payload.get("risk_coefficient"),
                min_investment=payload.get("min_investment"),
                expected_return=(payload.get("expected_return") or None),
                liquidity=(payload.get("liquidity") or None),
                horizon_months=payload.get("horizon_months"),
                source_file=path.name,
                raw_payload={
                    "headers": headers,
                    "row_values": row_values,
                },
            )

            db.add(product)
            stats.imported_rows += 1

    db.commit()
    stats.skipped_rows = stats.total_rows - stats.imported_rows
    return stats
