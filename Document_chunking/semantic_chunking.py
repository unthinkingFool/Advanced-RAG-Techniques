from collections import Counter
from math import sqrt
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

DOC_DIR=ROOT/"data"/"input"/"documents"

FALLBACK="""
# Information Security Policy (Version 4.2)

TechNova requires phishing-resistant multi-factor authentication for
administrators and employees accessing production. Customer accounts
support SAML SSO on qualifying plans. Production access follows least
privilege and is reviewed quarterly by the Security team.

Data is encrypted with AES-256 at rest and TLS 1.2 or later in transit.
Customer content is not used to train shared machine-learning models
without explicit written opt-in. Security logs are retained for 400
days; application logs are retained for 90 days.

Suspected security incidents must be reported to security@technova.example
immediately. Security acknowledges validated customer reports within one
business day. TechNova targets customer notification within 72 hours of
confirming an incident that affects customer data, subject to applicable
law and investigation constraints.

Secrets must be stored in the approved secrets manager, never in source
code, tickets, or chat. Critical vulnerabilities have a 7-day remediation
target; high vulnerabilities have a 30-day target.

"""

def load_text()->str:
    """
     Load the sample topic shifting text 
     returns:
         text used by the semantic chunking example. 
    """

    pdf_path=DOC_DIR/"meridian_harbor_synthetic_company_corpus.txt"
    if pdf_path.exists():
        text=pdf_path.read_text(encoding="utf-8",errors="ignore")
        return text
    else:
        return FALLBACK

def words(text:str)->Counter:
    """
    Count meaningful words in text. 
    Args :
         text to turn into word counts, 
    Returns : 
         counts for each normalized word. 
    """
    return Counter(re.findall(r"[a-z]{3,}",text.lower()))
    """
    explanation:
    r"[a-z]{3,}" -> Find sequences of consecutive lowercase letters with a minimum length of 3.
    example : text = "Hello WORLD! Python is AMAZING. AI is cool."
              output : ['hello', 'world', 'python', 'amazing', 'cool'] 
    Then a Counter object that returns how many times the word appears. 
    """

def cosine(left:Counter , right:Counter)->float:
    """
    Measure similarity between two word count vectors.
    Args:
        - `left`: first set of word counts
        - `right`: second set of word counts
    Returns:
         cosine similarity from 0 to 1.
    """

    """
    cosine similarity is : A and B two vectors . Then cos = ( A . B ) / ( SQRT(A) * SQRT(B) )
    So,
    example : left  = Counter({"search":2,"security":3,"revenue":7})
              right = Counter({"search":1,"security":4,"deploy":2,"seek":2})

              common       = left . right = sum (2*1 ,3*4) as common words are "search" and "security"
              norm_left    = sqrt(left vector value)  = sqrt ((2*2)+(3*3)+(7*7))
              norm_right   = sqrt(right vector value) = sqrt ((1*1)+(4*4)+(2*2)+(2*2))

              cosine_similarity = common / (norm_left*norm_right)
    """
    common = sum(left[key]*right[key] for key in left.keys() & right.keys())
    norm_left = sqrt(sum(value*value for value in left.values()))
    norm_right = sqrt(sum(value*value for value in right.values()))

    cosine_similarity = (common / (norm_left*norm_right)) if norm_left and norm_right else 0.0
    return cosine_similarity

def semantic_chunks(text:str, threshold:float=0.08)->list[str]:

    """
    Groups neighboring sentences with similar wording.
    Args:
        - `text`: document text to split
        - `threshold`: minimum similarity needed to join sentences
    Returns: 
        semantically grouped text chunks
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

    chunks = [[sentences[0]]] if sentences else []
    "Start the first chunk with the first sentence , if there is no sentences , keep an empty list"

    for previous , sentence in zip(sentences,sentences[1:]):
        """
                sentences = [
                    'hello world!',
                    'how are you?',
                    'i am learning rag.',
                    'semantic chunking is interesting!'
                ] "previous" variable would iterate over this 

                sentences[1:]= [
                    'how are you?',
                    'i am learning rag.',
                    'semantic chunking is interesting!'
                ] "sentence" variable would iterate over this

                cosine_similarity = between words(previous) and words(sentence)

        """
        cosine_similarity = cosine(words(previous),words(sentence))
        decison = "join" if cosine_similarity >= threshold else "split"

        if decison=="join":
            "if we get the decision of joining sentence into the last chunk, we would put this sentence into the last chunk"
            chunks[-1].append(sentence)

        else:
            "if we get the decision of splitting , we would put the sentence into a new chunk"
            chunks.append([sentence])

    "returns list of str , each string would be a chunk where sentences in the chunk would be joined by a space "
    return [" ".join(chunk) for chunk in chunks]


def main():
    text = load_text()
    print(f"[load] {len(text)} chars . ")

    chunks = semantic_chunks(text)
    print("total chunks : ",len(chunks))
    for index,chunk in enumerate(chunks):
        print("\nchunk index : ",index)
        print(chunk)

if __name__=="__main__":
    main()