from collections import Counter
from math import sqrt , log
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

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
### Headcount at year end was 286: Engineering 112, Customer Success 68,
Security 34, Sales and Marketing 42, People Operations 12, and Finance
and Administration 18. FY2026 priorities are EU resilience, faster
NovaFlow execution, and expansion of NovaSecure evidence automation.

"""

DOC_DIR=ROOT/"data"/"input"/"documents"

def load_text():
    return FALLBACK,"TechNova FY2025 Annual Report"

def tfidf_vectors(texts:list[str])->list[dict[str,float]]:
    """
    Create a TF-IDF vector for each input text
    Args:
        text: Text passages to convert into vectors
    Return:
        Sparse term-to-weight vectors in input order
    """

    tokenized = [re.findall(r"[a-z]{3,}",text.lower()) for text in texts]
    """
        texts = [
            "hello i am a student",
            "am swapnil das",
            "i am studying ai-ml",
            "i want to be a production ai-engineer"
        ]

        tokenized = [
            ["hello", "student"],
            ["swapnil", "das"],
            ["studying", "ml"],
            ["want", "production", "engineer"]
        ]
    """

    Document_Frequency = Counter(term for terms in tokenized for term in set(terms))

    """
        tokenized = [
                        ["hello", "student"],
                        ["swapnil", "das"],
                        ["studying", "ai", "ml"],
                        ["want", "production", "ai", "engineer"]
                    ]

        Counter(term for terms in tokenized for term in set(terms))

        Explanation:

        1. for terms in tokenized:
            Iterates over tokenized, selecting one document at a time.

            For example:
                - First iteration: terms = ["hello", "student"]
                - Second iteration: terms = ["swapnil", "das"]
                - Third iteration: terms = ["studying", "ai", "ml"]
                - Fourth iteration: terms = ["want", "production", "ai", "engineer"]

        2. for term in set(terms):
            Converts the current document's tokens into a set
            and iterates through the unique terms.

            This prevents duplicate words within the same document
            from being counted multiple times.

        3. Counter(...):
            Counter counts how many times each term appears in
            the generated iterable.

            Since we use set(terms), each term contributes only
            once per document.

            Example:
                tokenized = [
                    ["hello", "student", "hello"],
                    ["hello", "swapnil"],
                    ["student", "ai"]
                ]

                Counter result:
                    Counter({
                        "hello": 2,
                        "student": 2,
                        "swapnil": 1,
                        "ai": 1
                    })

            Here:
                - "hello" appears in 2 documents.
                - "student" appears in 2 documents.
                - "swapnil" appears in 1 document.
                - "ai" appears in 1 document.

            The resulting Counter represents Document Frequency (DF),
            which is used later to calculate Inverse Document
            Frequency (IDF).
    """

    count = len(texts)
    vectors = []

    for terms in tokenized:

        frequency = Counter(terms)

        vectors.append({
            term : value * (log( (1+count) / (1+Document_Frequency[term])) + 1 )
            for term ,value in frequency.items()
        })

        """
            for terms in tokenized:
                Iterates through each document's token list one at a time.

            1. frequency = Counter(terms)

                Counts how many times each word appears in the current
                document.

                Example:
                    terms = ["hello", "student", "hello"]

                    frequency = Counter(terms)

                    Result:
                        Counter({
                            "hello": 2,
                            "student": 1
                        })

                Here, "hello" appears twice and "student" appears once.

            2. vectors.append({...})

                Creates a TF-IDF vector for the current document
                and appends it to the vectors list.

                The dictionary comprehension iterates through
                frequency.items().

                - term: The current word.
                - value: Number of times the word appears in the document.

            3. TF-IDF calculation:

                value * (log((1 + count) /
                            (1 + Document_Frequency[term])) + 1)

                Here:

                - value:
                    Term Frequency (TF), representing how many times
                    the word appears in the current document.

                - count:
                    Total number of documents.

                - Document_Frequency[term]:
                    Number of documents containing the current word.

                - log(...):
                    Calculates the Inverse Document Frequency (IDF).
                    Words appearing in fewer documents receive a higher
                    IDF score.

                - +1:
                    Smooths the IDF calculation and ensures that
                    the IDF does not become zero.

                Finally, TF is multiplied by IDF to calculate
                the TF-IDF weight of each word.

            4. vectors.append():

                Appends the current document's TF-IDF dictionary
                to the vectors list.

                After processing all documents, vectors contains
                one TF-IDF vector for each input document.
        """

    return vectors

def cosine_similarity(left:dict[str,float] , right:dict[str,float])->float:
    """
    Measure similarity between two word count vectors.
    Args:
        - `left`: first term-weight vector
        - `right`: second term-weight vector
    Returns:
         cosine similarity from 0 to 1.
    """

    """
    cosine similarity is : A and B two vectors . Then cos = ( A . B ) / ( SQRT(A) * SQRT(B) )
    So,
    example : left  = {"search":2,"security":3,"revenue":7}
              right = {"search":1,"security":4,"deploy":2,"seek":2}

              common       = left . right = sum (2*1 ,3*4) as common words are "search" and "security"
              norm_left    = sqrt(left vector value)  = sqrt ((2*2)+(3*3)+(7*7))
              norm_right   = sqrt(right vector value) = sqrt ((1*1)+(4*4)+(2*2)+(2*2))

              cosine_similarity = common / (norm_left*norm_right)
    """
    common = sum(left.get(key)*right.get(key) for key in left.keys() & right.keys())
    norm_left = sqrt(sum(value*value for value in left.values()))
    norm_right = sqrt(sum(value*value for value in right.values()))

    cosine_similarity = (common / (norm_left*norm_right)) if norm_left and norm_right else 0.0
    return cosine_similarity


def main():

    texts,title=load_text()
    section,records="overview",[]

    for line in texts.splitlines():

        if line.startswith("#"):

            section = line.lstrip("#").strip()
        
        elif line.strip():
            context=f"Document: {title}, section: {section}"
            records.append({"raw":line.strip(),"contexual":context+line.strip()})

    query = "what is the dept details of engineering?"

    raw_texts =[record["raw"] for record in records]
    contexual_text = [record["contexual"] for record in records]

    """
    Transforming query , raw text and contexual text into tf_idf vectors
    """
    vectors = tfidf_vectors([query,*raw_texts,*contexual_text])

    query_vector=vectors[0]
    raw_vectors=vectors[1:1+len(records)]
    contexual_vectors=vectors[1+len(records):]

    sorted_raw_indices = sorted(
        range(len(records)),
        key= lambda i: cosine_similarity(query_vector,raw_vectors[i]),
        reverse=True
    )

    sorted_context_indices = sorted(
            range(len(records)),
            key= lambda i: cosine_similarity(query_vector,contexual_vectors[i]),
            reverse=True
        )

    best_raw_text = sorted_raw_indices[0]
    best_context_index = sorted_context_indices[0]
    
    print(f"Query           : {query}")
    print(f"Rsw Score       : {cosine_similarity(query_vector,raw_vectors[best_raw_text]):.3f} , \nRaw text : {records[best_raw_text]["raw"]}")
    print(f"Context Score   : {cosine_similarity(query_vector,contexual_vectors[best_context_index]):.3f} ,\nContext :{records[best_context_index]["contexual"]}")
    

if __name__=="__main__":
    main()



"""
Output : 
Query           : what is the dept details of engineering?
Rsw Score       : 0.000 , 
Raw text : $48.6 million, up 35% from $36.0 million in FY2024. Subscription revenue
Context Score   : 0.093 ,
Context :Document: TechNova FY2025 Annual Report, 
         section: Headcount at year end was 286: Engineering 112, Customer Success 68,and Administration 18. 
                  FY2026 priorities are EU resilience, faster

"""