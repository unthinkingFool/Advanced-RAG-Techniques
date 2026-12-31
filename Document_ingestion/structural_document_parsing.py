from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


FALLACK="""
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

DOC_DIR=ROOT/"data"/"input"/"documents"

def load_markdown()->tuple[str,str]:
    path=DOC_DIR/"products_and_pricing.md"
    if path.exists():
        return path.read_text(encoding="utf-8",errors="ignore"), path.name
    else:
        return FALLACK,"inline_fallback.md"

def parse_doc(text:str)->list[dict]:
    """
    Split markdown into sections with heading paths.
    Args: 
        text (markdown text to parse)
    Returns: 
        section records containing paths and body text 

    """
    headings:list[str]=[]
    sections:list[dict]=[]
    body:list[str]=[]

    def emit()->None:
        "Save the current section and clear its body"
        content="\n".join(body)
        if content:
            sections.append({
                "path":" > ".join(headings) or "Document",
                "text":content
            })

        body.clear()

    for line in text.splitlines():

        """
         if line starts with # and followed by a white space then its a heading
        """
        if line.startswith("#") and line.lstrip("#").startswith(" "):

            """
            If we have body content over any heading previously , we should call this emit function to store that content and heading in sections
            """
            emit()

            """
            example : 
            # This is a Heading         -> line 1
            ## This is a sub heading    -> line 2
            ### This is the paragraph   -> line 3

            len(line 1) - len(line 1.lstrip("#")) = 1 level
            len(line 2) - len(line 2.lstrip("#")) = 2 level 
            len(line 3) - len(line 3.lstrip("#")) = 3 level
              
            title = line 1 [level : ].strip()   -> "This is a Heading"

            headings[level-1:] = [title] this means ->

            headings[0]=["This is a Heading"]
            headings[1]=["This is a sub heading"]
            headings[2]=["This is the paragraph"]

            headings = ["This is a Heading","This is a sub heading","This is the paragraph"]

            If any headings[0,1,2] is finished with the text and another heading of that level appears -> this automatically overrides that heading 
            and under that append the body

            """

            level= len(line)-len(line.lstrip("#"))
            title=line[level:].strip()
            headings[level-1:] = [title]

        else:
            """
            If the line is heading type or sub heading or paragraph heading -> then append the line in body

            """
            body.append(line)

    emit()

    return sections


def main():
    text,source=load_markdown()
    print(f"[loaded] {source}")
    sections=parse_doc(text)
    print(f"[parsed] {len(sections)}")
    for index,section in enumerate(sections):
        print("\n")
        print("index : ",index)
        print("path  : ",section["path"])
        print("text  : ",section["text"])
        print("\n")


if __name__=="__main__":
    main()