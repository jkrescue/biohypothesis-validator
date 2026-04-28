"""PubMed E-utilities wrapper — search abstracts by query terms."""

import os
import time
import asyncio
import xml.etree.ElementTree as ET
from typing import Any

import httpx
from langchain_core.tools import tool

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL  = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
_PUBMED_API_KEY = os.getenv("PUBMED_API_KEY", "")
_RATE_DELAY = 0.11 if _PUBMED_API_KEY else 0.35  # 10 / 3 req-per-sec


def _common_params() -> dict:
    p: dict[str, Any] = {"db": "pubmed"}
    if _PUBMED_API_KEY:
        p["api_key"] = _PUBMED_API_KEY
    return p


def search_pubmed_sync(query: str, max_results: int = 10) -> list[dict]:
    """Search PubMed and return list of {pmid, title, abstract, year, authors}."""
    params = {**_common_params(), "term": query, "retmode": "json",
              "retmax": max_results, "usehistory": "y"}
    with httpx.Client(timeout=30) as client:
        r = client.get(ESEARCH_URL, params=params)
        r.raise_for_status()
        data = r.json()

    result = data.get("esearchresult", {})
    pmids: list[str] = result.get("idlist", [])
    if not pmids:
        return []

    time.sleep(_RATE_DELAY)

    fetch_params = {
        **_common_params(),
        "id": ",".join(pmids),
        "rettype": "abstract",
        "retmode": "xml",
    }
    with httpx.Client(timeout=30) as client:
        r = client.get(EFETCH_URL, params=fetch_params)
        r.raise_for_status()
        xml_text = r.text

    return _parse_pubmed_xml(xml_text)


def _parse_pubmed_xml(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    papers = []
    for article in root.findall(".//PubmedArticle"):
        pmid_el = article.find(".//PMID")
        pmid = pmid_el.text if pmid_el is not None else ""

        title_el = article.find(".//ArticleTitle")
        title = "".join(title_el.itertext()) if title_el is not None else ""

        abstract_parts = article.findall(".//AbstractText")
        abstract = " ".join("".join(p.itertext()) for p in abstract_parts)

        year_el = article.find(".//PubDate/Year")
        year = year_el.text if year_el is not None else ""

        authors = []
        for author in article.findall(".//Author")[:3]:
            last = author.findtext("LastName", "")
            fore = author.findtext("ForeName", "")
            if last:
                authors.append(f"{last} {fore}".strip())

        papers.append({
            "pmid": pmid,
            "title": title,
            "abstract": abstract[:350],  # truncate for LLM context
            "year": year,
            "authors": authors,
        })
    return papers


# LangChain tool wrapper
@tool
def pubmed_search(query: str, max_results: int = 8) -> str:
    """Search PubMed for scientific papers. Returns titles and abstracts as text.

    Args:
        query: PubMed search query (supports boolean operators AND/OR/NOT)
        max_results: max number of papers to return (default 8)
    """
    papers = search_pubmed_sync(query, max_results)
    if not papers:
        return "No papers found for this query."
    lines = []
    for i, p in enumerate(papers, 1):
        authors_str = "; ".join(p["authors"]) + (" et al." if len(p["authors"]) == 3 else "")
        lines.append(
            f"[{i}] PMID:{p['pmid']} ({p['year']}) {p['title']}\n"
            f"    Authors: {authors_str}\n"
            f"    Abstract: {p['abstract']}\n"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    results = search_pubmed_sync("EGFR inhibitor non-small cell lung cancer", max_results=3)
    for p in results:
        print(p["pmid"], p["year"], p["title"][:80])
