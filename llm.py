from langchain_ollama import ChatOllama

def get_llm():

    llm = ChatOllama(
        model="qwen3.5:4b", # or "qwen3.5:9b"
        temperature=0.2
    )

    return llm

# llm=get_llm()
# print(llm.invoke("hello i am swapnil"))