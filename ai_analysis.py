from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel
from dotenv import load_dotenv
load_dotenv()

# os.environ.get("GOOGLE_API_KEY")

PROVIDERS = {
    "OpenAI": lambda: ChatOpenAI(model="gpt-6-luna"),
    "Gemini": lambda: ChatGoogleGenerativeAI(model="gemini-3.5-flash"),
}

class Skills(BaseModel):
    skills: list[str]

class Analysis(BaseModel):
    matched: list[str]
    missing: list[str]
    advice: str

def analyse(cv: str, job: str, provider: str) -> Analysis:
    llm = PROVIDERS[provider]()

    # 1. Split the CV into overlapping chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    chunks = splitter.split_text(cv)

    # 2. Extract skills from every chunk
    extractor = llm.with_structured_output(Skills)
    results = extractor.batch(
        [
            "List the skills, tools, education and work experience "
            f"(with dates) shown in this part of a CV:\n\n{c}"
            for c in chunks
        ]
    )
    skills = sorted({s for r in results for s in r.skills})

    # 3. Compare the combined skills with the job
    comparer = llm.with_structured_output(Analysis)
    return comparer.invoke(
        f"CV skills: {skills}\n\nJob description:\n{job}\n\n"
        "List matched and missing skills and give short advice."
    )


