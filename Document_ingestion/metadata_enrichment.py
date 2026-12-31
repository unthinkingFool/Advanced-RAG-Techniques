from datetime import datetime,timezone,date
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

DOC_DIR=ROOT/"data"/"input"/"documents"

def infer_doc(text:str)->list[str]:
    """
    Find known topic words in document text.
    Args:
    - `text`: document text to inspect
    Returns:
    - topic names found in the text 
    """

    topics=["security","deployment","report","product","revenue","business","sales"]
    lowered=text.lower()
    return [topic for topic in topics if topic in lowered]

def enrich_metadata(path:Path | None, text:str)->dict:
    """
    Build useful metadata for a document.
    Args:
        - `path`: source file path, or `None`
        - text  : a document text is being described
    Returns: 
            `metadata` about the content
    """

    if path:

        # returns the stats of the file path
        stat=path.stat()
        # get the file modified datetime 
        modified = datetime.fromtimestamp(stat.st_mtime,timezone.utc).date().isoformat()

        source,extension=path.name , path.suffix.lower().lstrip(".")

    else:
        modified,source,extension= str(date.today()) , "document.txt","txt"

    """
        Will replace _ and - from source path name with blank space
        and .title() ---> Return a version of the string where each word is titlecased.
        like:
        source_file-path_01   ----> Source File Path 01
    """
    title = re.sub(r"[-_]+", " ", Path(source).stem).title()

    return {
        "source":source,
        "title":title,
        "format":extension,
        "modified_date":modified,
        "length of text":len(text),
        "topics": infer_doc(text),
        "organization":"Name of the org",
    }


def main():
    files=sorted([*DOC_DIR.glob("*.md"),*DOC_DIR.glob("*.txt")])
    # we would read just one file
    path=files[0] if files else None

    text=path.read_text(encoding="utf-8",errors="ignore") if path else FALLACK
    print(f"[loaded] {path.name if path else "inline text"}")

    # getting the metadata for the file
    metadata=enrich_metadata(path,text)
    
    for key,value in metadata.items():
        print("key : ",key," | value : ",value)

if __name__=="__main__":
    main()