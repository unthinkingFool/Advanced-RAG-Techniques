from collections import Counter
from math import sqrt
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

DOC_DIR=ROOT/"data"/"input"/"documents"

FALLBACK="""
# TechNova FY2025 Annual Report (Fictional)

## Revenue
### For the fiscal year ended June 30, 2025, TechNova recorded revenue of
$48.6 million, up 35% from $36.0 million in FY2024. Subscription revenue
was $43.2 million and professional services revenue was $5.4 million.
Gross margin was 74%. Operating expenses were $38.7 million and net loss
was $2.8 million. Cash at year end was $21.4 million.

## Product Revenue
### Product revenue mix was NovaDesk 46%, NovaFlow 34%, and NovaSecure 20%.
Customer count rose from 930 to 1,180 by fiscal year end, while gross
revenue retention was 94%. No single customer represented more than 6%
of revenue.

## Dept Details
### Headcount at year end was 286: Engineering 112, Customer Success 68,
Security 34, Sales and Marketing 42, People Operations 12, and Finance
and Administration 18. FY2026 priorities are EU resilience, faster
NovaFlow execution, and expansion of NovaSecure evidence automation.

"""

def load_text()->tuple[str,str]:
    """
     Load the sample topic shifting text 
     returns:
         text used by the semantic chunking example. 
    """

    return FALLBACK,"TechNova FY2025 Annual Report"


def contextualize_chunks(text:str,title:str) -> list[dict]:
    """
    Add document and section content to text chunks
    Args:
        text  : Markdown text to split into chunks
        title : Title used as document context

    Return :
        Original chunks paired with context-rich text
    """

    section = "overview"

    chunks = []

    for line in text.splitlines():

        if line.startswith("#"):
            "get the section name from the heading"
            section = line.lstrip("#").strip()

        elif line.strip():
            "if the line is not a heading , then add a context of document title and section name with the original text"
            context = f"Document:{title} . Section:{section}"
            chunks.append({"original_text":line.strip(),"embedding_text":f"{context} {line.strip()}"})

    return chunks


def overlap_score(query:str,text:str)->int:
    """
    Count meaningful words shared by a query and text.
    Args:
        - `query`: search question to compare
        - `text`: candidate text to score
    Returns: 
        - number of shared terms
    """

    query_words = set(re.findall(r"[a-z]{3,}",query.lower()))
    """
    Suppose query is "What is the revenue for TechNova in FY2025?" => terms = {"what","the","revenue","for","technova","FY2025"}
    """

    """
    Score would be the common number of unique words among query and text
    """
    score = len( query_words & set(re.findall(r"[a-z]{3,}",text.lower())) )
    return score



def main():

    text,title=load_text()
    chunks=contextualize_chunks(text,title)

    query = "what is the product revenue mix of Novadesk ? "
    ranked_chunks = sorted (
        chunks,
        key= lambda chunk : overlap_score(query,chunk["original_text"]),
        reverse=True
    )

    best = ranked_chunks[0:2]
    print("query      : ",query)
    print("best chunk : ",best)

if __name__=="__main__":
    main()