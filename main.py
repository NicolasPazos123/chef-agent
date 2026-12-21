import json
import logging

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from photo_decoder import crear_mensaje_con_foto
from prompt import PREGUNTA_INICIAL, SYSTEM_PROMPT
from tools import TOOLS

load_dotenv()

# --- Configuración del logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logging.getLogger("httpx").setLevel(logging.WARNING)  # silencia logs internos de las librerías
logger = logging.getLogger("chef")

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    max_retries=5,
)

agent = create_agent(
    model=model,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT,
)


def main() -> None:
    logger.info("📸 Leyendo la foto...")
    mensaje = crear_mensaje_con_foto("foto.jpg", PREGUNTA_INICIAL)

    logger.info("👨‍🍳 El chef está pensando...")
    respuesta_final = None

    for paso in agent.stream({"messages": [mensaje]}, stream_mode="updates"):
        for nodo, datos in paso.items():
            if not datos or "messages" not in datos:
                continue
            ultimo = datos["messages"][-1]

            if nodo == "model" and ultimo.tool_calls:
                for llamada in ultimo.tool_calls:
                    logger.info("🔍 Buscando en internet: %s", llamada["args"].get("query"))

            elif nodo == "tools":
                resultados = json.loads(ultimo.content).get("results", [])
                logger.info("📚 Tavily encontró %d resultados:", len(resultados))
                for r in resultados:
                    logger.info("   • %s", r["url"])

            elif nodo == "model":
                respuesta_final = ultimo

    logger.info("✅ ¡Receta lista!")
    print()
    print(respuesta_final.text)


if __name__ == "__main__":
    main()
