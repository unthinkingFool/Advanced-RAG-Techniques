from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

FALLACK="""
# TechNova FY2025 Annual Report (Fictional)

For the fiscal year ended June 30, 2025, TechNova recorded revenue of
$48.6 million, up 35% from $36.0 million in FY2024. Subscription revenue
was $43.2 million and professional services revenue was $5.4 million.
Gross margin was 74%. Operating expenses were $38.7 million and net loss
was $2.8 million. Cash at year end was $21.4 million.

Product revenue mix was NovaDesk 46%, NovaFlow 34%, and NovaSecure 20%.
Customer count rose from 930 to 1,180 by fiscal year end, while gross
revenue retention was 94%. No single customer represented more than 6%
of revenue.

Headcount at year end was 286: Engineering 112, Customer Success 68,
Security 34, Sales and Marketing 42, People Operations 12, and Finance
and Administration 18. FY2026 priorities are EU resilience, faster
NovaFlow execution, and expansion of NovaSecure evidence automation.


"""


"""
FOR DOCUMENT CLEANING , MOST IMPORTANT THING IS ***REGULAR EXPERSSION*** 
"""


def load_document()->tuple[str,str]:
    return FALLACK, "TechNova_FY2025_Annual_Report_(Fictional).md"

def clean_doc(text:str)->str:
    """    
    Clean common extraction noise from document text.
    Args:
    - `text`: raw document text to clean
    Returns:
    - cleaned text with normalized spacing
    """
    lines=[]
    for line in text.splitlines():
        stripped_line=line.strip()

        ### CAN PERFORM SOME SORT OF REGULAR EXPRESSION MATCHING FOR BETTER METADATA CLEANING

        lines.append(stripped_line)

    text="\n".join(lines)
    ### CAN PERFORM SOME SORT OF REGULAR EXPRESSION MATCHING FOR BETTER METADATA CLEANING

    return text.strip()

def main():
    raw_text,source=load_document()
    cleaned=clean_doc(raw_text)
    print(f"[source] {source} [text] {cleaned}")


if __name__=="__main__":
    main()