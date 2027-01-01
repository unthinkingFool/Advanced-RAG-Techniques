"""
parent     -> 001 or EmpBenefits
child - 01 -> Health Checkup
child - 02 -> Accomodation
child - 03 -> Retirement

under one parent , there would be multiple childs related and having their own context
"""

from pathlib import Path
import re
import uuid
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

def build_hierarchy(text:str)->tuple[dict[str,str],list[dict]]: # dict for parent and list[dict] for children
    """
    Create paragraph parents and sentence children.
    Args:
        - `text`: document text to organize
    Returns:
        - parent paragraphs and their linked child records

    children           = best matched sentence with the query
    parent paragraph   = contains the best match paragraph with the query
    """

    # suppose text = "hello \n i am swapnil \n \n working as ai engineer" => paragraphs = ["hello","i am swapnil","working as ai engineer"]
    paragraphs = [p.replace("\n"," ").strip() for p in re.split(r"\n\s*\n",text) if p.strip()]  

    parents,children={},[]

    for paragraph in paragraphs:

        # generated a unique id for parent
        parent_id = uuid.uuid5(uuid.NAMESPACE_URL , paragraph).hex[:8]

        parents[parent_id]=paragraph

        for sentence in re.split(r"(?<=[.!?])\s+",paragraph):
            """
            r"(?<=[.!?])\s+" = Split the text wherever one or more whitespace characters occur immediately after ., !, or ?
            
            text = Hello World! How Are You? I am learning RAG. Semantic chunking is interesting!
            sentences = [
                            'hello world!',
                            'how are you?',
                            'i am learning rag.',
                            'semantic chunking is interesting!'
                        ]
                "sentence" variable would iterate over this
            """
            if sentence:
                children.append({
                    "parent_id":parent_id,
                    "text":sentence
                })


    return parents,children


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
    text=load_text()
    parents,children = build_hierarchy(text)

    query = " what is the total income or revenue for this year?"

    ranked_children = sorted (
        children,
        key= lambda child : overlap_score(query,child["text"]),
        reverse=True
    )
    """
    Suppose child-1 score = 3
            child-2 score = 1
            child-3 score = 4

    after sorting ranked_children = [ child-3 , child-1 , child-2 ] in descending order (as reverse = True )
    """

    best = ranked_children[0]

    print("query            : ",query)
    print("best child match : ",best["text"])
    print("extended parent  : ",parents[best["parent_id"]])


if __name__ == "__main__":
    main()

    