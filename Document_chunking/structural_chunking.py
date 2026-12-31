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
###Product revenue mix was NovaDesk 46%, NovaFlow 34%, and NovaSecure 20%.
Customer count rose from 930 to 1,180 by fiscal year end, while gross
revenue retention was 94%. No single customer represented more than 6%
of revenue.

## Dept Details
###Headcount at year end was 286: Engineering 112, Customer Success 68,
Security 34, Sales and Marketing 42, People Operations 12, and Finance
and Administration 18. FY2026 priorities are EU resilience, faster
NovaFlow execution, and expansion of NovaSecure evidence automation.

"""

def load_text()->str:
    """
     Load the sample topic shifting text 
     returns:
         text used by the semantic chunking example. 
    """

    return FALLBACK


"""
This is  the "sturctural_document_parsing.py" code first to collect the structural data from text
"""
def structural_chunks(text:str,max_words:int = 28) -> list[str]:
    """
    Create size-limited chunks that preserve headings
    Args :
         text      : markdown text to split, 
         max words : and maximum words allowed in each chunk. 
    Returns :
         chunks with their section headings. 
    """
    path:list[str]=[]                       # track of current heading hierarchy
    sections:list[tuple[str,list[str]]]=[]  # holds all the headings and the data under each heading
    paragraphs:list[str]=[]                 # holds paragraph that belong to the current section
    paragraph_lines:list[str]=[]            # holds the paragraph lines that together confines the paragraph

    def flush_paragraph():
        """Save collected lines as paragraphs and clear the paragraph lines """
        if paragraph_lines:
            paragraphs.append(" ".join(paragraph_lines))
            paragraph_lines.clear()

    def flush_section():
        """
        Save the current section and clear its paragraph
        """
        flush_paragraph()
        
        if paragraphs:
            sections.append(
                (" > ".join(path) if path else "Document",
                paragraphs.copy())
            )
            paragraphs.clear()


    for line in text.splitlines():

        if line.startswith("#") and line.lstrip("#").startswith(" "):

            flush_section()

            level=len(line)-len(line.lstrip("#"))
            path[level-1:]=[line[level:].strip()]

        elif not line.strip():
            flush_paragraph()

        elif line.strip():
            paragraph_lines.append(line.strip())

    flush_section()

    chunks=[]

    """
    Chunks would have their heading and each chunk will have maximum max_words number of words.
    """
    for heading , paragraphs in sections:

        current:list[str]=[] # contains current chunk heading and text
        current_words = 0    # contain current chunk word number

        for paragraph in paragraphs:

            words = paragraph.split()
            """
            If a paragraph has more words than max_words , then that paragraph should be divided into pieces
            """
            pieces = [" ".join(words[ i : i+max_words ]) for i in range(0,len(words),max_words)]

            for piece in pieces:
                piece_words = len(piece.split())

                if current and current_words + piece_words > max_words:
                    """
                    if this condition is true , then the current cannot contain any further pieces.
                    we need to store that current in chunks 
                    then we would reset the current and current_words count to continue appending the pieces
                    """
                    chunks.append({"section":heading, "text":"\n".join(current)})
                    current=[]
                    current_words=0

                current.append(piece)
                current_words+=piece_words

            if current:
                chunks.append({"section":heading, "text":"\n".join(current)})

    return chunks


def main():
    text=load_text()
    chunks=structural_chunks(text)

    print(f"[loaded] {len(text)}")
    print(f"number of chunks {len(chunks)}")

    for chunk in chunks:
        print("\nsection : ",chunk["section"])
        print("text    : ",chunk["text"])



if __name__ == "__main__":
    main()

