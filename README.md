# 👨‍🍳 Chef Agent

**Snap a photo of your ingredients and get a real recipe back.**

Chef Agent is an AI agent built with **LangChain 1.x** that looks at a photo of food or ingredients, searches the web for real recipes that match, and answers with one recipe in a clear, structured format, including the source it came from.

It runs entirely on free tiers (Google Gemini + Tavily).

---

## ✨ Example

**Input:** a photo of a plate with grilled beef, white rice, beans and fried green plantains.

**Output:**

```text
**Ingredientes que veo:** Carne de res (asada), arroz blanco cocido, fréjol cocinado
en salsa y patacones (plátano verde frito).

**Receta:** Arroz con menestra, carne asada y patacones (plato típico ecuatoriano)

**Ingredientes:**
- 2 tazas de arroz blanco cocido
- 2 tazas de fréjol cocinado
- 1 filete de carne de res para asar
- 2 plátanos verdes
- 1 cebolla colorada picada (necesitarías comprar si no tienes)
- Comino, sal y aceite

**Pasos:**
1. Prepara la menestra: haz un refrito y cocina el fréjol 15 minutos hasta que espese.
2. Sazona la carne y ásala 2 minutos por lado en una plancha bien caliente.
3. Fríe el verde, aplástalo y vuelve a freírlo hasta que quede crocante.
4. Sirve el arroz con la menestra, la carne encima y los patacones a los lados.

**Tiempo aproximado:** 30 minutos

**Fuente:** https://sopasecuatorianas.com/arroz-con-menestra
```

> The agent answers in Spanish by design: its system prompt targets home cooks in Ecuador.

---

## 🧠 How it works

The agent follows LangChain's tool-calling loop: the model **decides on its own** when it needs to search, the Python code **executes** the search, and the model reads the results before answering.

```mermaid
flowchart LR
    A[📸 Photo] --> B[photo_decoder<br/>base64 + text]
    B --> C{🤖 Gemini<br/>agent}
    C -- needs recipes --> D[🌐 Tavily search]
    D -- results --> C
    C -- has enough info --> E[🍽️ Recipe + source]
```

1. **See:** the photo is encoded in base64 and sent together with a question in a single multimodal message.
2. **Search:** the model identifies the ingredients and calls the Tavily search tool with a query it writes itself.
3. **Read and decide:** it reads the results. If they're not enough, it can search again.
4. **Answer:** it writes one recipe in the format defined by the system prompt, citing the page it used.

---

## 🛠️ Tech stack

| Tool | Purpose |
|---|---|
| [LangChain 1.x](https://docs.langchain.com/) | `create_agent`, messages, tool calling (runs on LangGraph) |
| [Google Gemini](https://ai.google.dev/) (`gemini-3.5-flash-lite`) | Multimodal model: understands text and images |
| [Tavily](https://tavily.com/) | Web search API built for AI agents |
| [uv](https://docs.astral.sh/uv/) | Python package and environment manager |
| Python `logging` | Step-by-step observability of the agent |

---

## 📁 Project structure

```text
chef-agent/
├── main.py            # Builds the agent, runs it and logs every step
├── prompt.py          # System prompt: role, task, rules and output format
├── photo_decoder.py   # Turns an image into a multimodal HumanMessage (base64)
├── tools.py           # Tavily web search tool
├── pyproject.toml     # Dependencies
└── .env               # API keys (not committed)
```

Each file has a single responsibility, so the prompt can be tuned or a new tool added without touching the rest of the code.

---

## 🚀 Getting started

### 1. Requirements
- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- A free [Google AI Studio](https://aistudio.google.com/apikey) API key
- A free [Tavily](https://app.tavily.com/) API key (1,000 credits/month)

### 2. Install
```bash
git clone https://github.com/NicolasPazos123/chef-agent.git
cd chef-agent
uv sync
```

### 3. Add your API keys
Create a `.env` file in the project root:
```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

### 4. Run it
Put a photo named `foto.jpg` in the project root (`.png` and `.webp` also work if you change the file name in `main.py`), then run:
```bash
uv run main.py
```

You can also test the pieces on their own:
```bash
uv run photo_decoder.py   # checks the image encoding
uv run tools.py           # runs a sample Tavily search
```

---

## 🔍 Observability

`main.py` streams the agent with `stream_mode="updates"`, so every step of the LangGraph loop (`model` → `tools` → `model`) is logged with a timestamp:

```text
05:19:46 | INFO | 📸 Leyendo la foto...
05:19:46 | INFO | 👨‍🍳 El chef está pensando...
05:19:49 | INFO | 🔍 Buscando en internet: receta carne asada con arroz frijoles y patacones
05:19:50 | INFO | 📚 Tavily encontró 3 resultados:
05:19:50 | INFO |    • https://sopasecuatorianas.com/arroz-con-menestra
05:19:50 | INFO |    • https://www.cocinaenlinea.com/2016/12/arroz-con-menestra-de-frejol-y-carne.html
05:19:50 | INFO |    • https://www.turecetatradicional.com/recetas/arroz-con-menestra-y-carne-asada
05:19:54 | INFO | ✅ ¡Receta lista!
```

This makes it easy to see what the agent searched for, how long each step took, and whether the cited source really came from the search results.

---

## 💡 Design decisions

- **Search before answering.** Without search, the model described the ingredients correctly but guessed the wrong country for the dish. The system prompt now requires a web search before giving a recipe, and the answer must cite its source, which reduces hallucinations.
- **Say "I'm not sure" instead of guessing.** The prompt tells the model to flag ingredients it can't identify clearly.
- **Fixed `search_depth="basic"`.** Left to itself, the model sometimes picked `advanced` search, which costs more credits. Fixing it keeps usage within the free tier.
- **Automatic MIME type detection.** `mimetypes.guess_type` reads the file extension, so the image type always matches the file.
- **Retries on server errors.** `max_retries=5` handles temporary `503` errors from the free tier.
- **Keys and photos stay local.** `.env` and `foto.jpg` are in `.gitignore`. Photos can carry EXIF metadata such as GPS location.

---

## 🗺️ Roadmap

- [ ] Choose the image from the command line instead of a fixed file name
- [ ] Conversation memory (`checkpointer` + `thread_id`) for follow-ups like "and without onion?"
- [ ] Simple web interface to upload a photo from the phone
- [ ] Restrict searches to trusted recipe sites

---

## 🙏 Credits

Built while following the LangChain course by Mohamad Hachem ([video](https://www.youtube.com/watch?v=wCkd8UYPn9c) · [original repo](https://github.com/Mohamad-Hachem/ACL_FastEat_Agent)), adapted to Google Gemini and free-tier tools, with added logging, Spanish prompts and design changes of my own.

## 👤 Author

**Nicolás Pazos** · Systems Engineering student, Universidad de Especialidades Espíritu Santo (UEES), Ecuador
GitHub: [@NicolasPazos123](https://github.com/NicolasPazos123)
