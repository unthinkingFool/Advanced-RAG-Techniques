from pathlib import Path
import re
import sys

"""

 Path(__file__).resolve()               -> this is our current file path
 Path(__file__).resolve().parents[1]    -> one level back directory
 sys.path.insert(0,str(ROOT))           -> inserting this ROOT directory path to the python file system at 0 index

 """
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

PDF_DIR=ROOT/"data"/"input"/"pdfs"

def classify_line(line:str)->str:
    """
    Classify an extracted PDF line by its visible structure. 
    Args:
            Line text line read from a PDF page 
    Returns: 
            A level, such as heading, table-row, or paragraph. 
    """

    words=line.split()

    # custom logics
    if len(words)<=10 and (line.isupper() or line.endswith(":")):
        return "heading"

    """
            table row find : r"\s{2,}|\|"
            \s{2,}  -> find 2 or more white space characters
            |       -> or
            \|      -> find a literal pipe character
    """
    if len(re.findall(r"\s{2,}|\|",line)) >=2:
        return "table-row"

    return "paragraph"



def parse_pdf(path:Path)-> list[dict]:
    """
    Extract structured text blocks from a PDF.
    Args: 
        path to PDF file to read
    Returns: 
        records containing each block's text and location 
    """

    records=[]

    try:
        import pymupdf
    except Exception as e:
        raise ValueError("error importing pymupdf : ",str(e))

    with pymupdf.open(path) as pdf:

        for page_num,page in enumerate(pdf,start=1):
            blocks=page.get_text("blocks",sort=True) # getting the blocks from each page of the pdf

            for block_num , block in enumerate(blocks,start=1):
                raw_text=block[4].strip() # getting the raw text from each block

                if raw_text:
                    raw_lines=[line for line in raw_text.splitlines() if line.strip()]

                    kind = (
                        "table-row" if any(classify_line(line)=="table-row" for line in raw_lines)
                        else classify_line(raw_text)
                    )

                    records.append(
                        {
                            "source":pdf.name,
                            "page_number":page_num,
                            "block_number":block_num,
                            "kind":kind,
                            "text":" ".join(raw_text.split())
                        }
                    )

    return records

def main():
    pdfs=PDF_DIR.glob("*.pdf")

    if not pdfs:
        print("\nno pdfs found in the directory")
        return

    for pdf in pdfs:
        print(f"\n loading pdf : {pdf.name}")

        try:
            records=parse_pdf(pdf)

        except RuntimeError as e:
            print(f"error while parsing pdf {pdf.name} : ",str(e))
            return

        pages={item["page_number"] for item in records}
        print(f"[parsed] {len(records)} blocks accross {len(pages)} pages")

        for item in records[:5]:
            print(f"page {item["page_number"]} , kind {item["kind"]} | {item["text"][:50]}")


if __name__=="__main__":
    main()