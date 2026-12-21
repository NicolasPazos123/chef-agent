from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()  # Tavily necesita su API key al momento de crearse

buscador_recetas = TavilySearch(
    max_results=3,
    search_depth="basic",
)

TOOLS = [buscador_recetas]

if __name__ == "__main__":
    resultado = buscador_recetas.invoke({"query": "receta con arroz, frejol y plátano verde"})
    for r in resultado["results"]:
        print("-", r["title"])
        print(" ", r["url"])
