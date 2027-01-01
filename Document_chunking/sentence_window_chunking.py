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

def load_text()->str:
    """
     Load the sample topic shifting text 
     returns:
         text used by the semantic chunking example. 
    """

    return FALLBACK

def build_window(text:str,radius:int=1)->list[dict]:
    """
    Build a context window around every sentence.
    Args:
        - `text`: document text to split into sentences
        - `radius`: neighboring sentences included on each side
    Returns: 
        records containing each focused sentence and window.
    """

    sentences= [s.strip() for s in re.split(r"(?<=[.!?])\s+",text.lower()) if s.strip()]
    """
        r"(?<=[.!?])\s+" = Split the text wherever one or more whitespace characters occur immediately after ., !, or ?
        
        text = Hello World! How Are You? I am learning RAG. Semantic chunking is interesting!
        sentences = [
                        'hello world!',
                        'how are you?',
                        'i am learning rag.',
                        'semantic chunking is interesting!'
                    ]
            
    """

    records = []

    for index,sentence in enumerate(sentences):

        start,end = max(0,index-radius), min(len(sentences), index+radius+1)
        """
            start = max(0,index-radius)
            end   = min(len(sentences), index+radius+1

            suppose we have 20 sentences and radius is 5
            we are now index = 7

            so our start would be from 2nd senctence and end would be at 13th sentence
            so start = 7-5 = 2      and end = 5+7+1 = 13

            Edge case : Suppose there are 4 sentences and we are at index 2
            radius is 3
            so start would be from 2-4 = -2 invalid , so start from 0th index
            end would be at 2+3+1 = 6 invalid , so end would be at len(sentences) = 4

        """

        records.append({
            "focus":sentence,
            "window": " ".join(sentences[start:end])
        })

    return records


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
    records = build_window(text)

    query = "Give me the dept details."

    ranked_records = sorted(
        records,
        key=lambda record : overlap_score(query,record["focus"]),
        reverse=True
    )

    best_record = ranked_records[0]

    print("Query               : ",query)
    print("best focus sentence : ",best_record["focus"]) 
    print("best window         : ",best_record["window"])


if __name__=="__main__":
    main()

