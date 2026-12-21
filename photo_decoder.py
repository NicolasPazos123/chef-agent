import base64
import mimetypes

from langchain.messages import HumanMessage

def foto_a_base64(ruta: str) -> str:
    '''Lee una imagen y la devuelve codificada en base 64'''
    with open(ruta, "rb") as archivo:
        return base64.b64encode(archivo.read()).decode("utf-8")

def crear_mensaje_con_foto(ruta: str, texto: str) -> HumanMessage:
    """Arma un HumanMessage con texto + imagen, listo para el agente."""
    mime_type, _ = mimetypes.guess_type(ruta)
    return HumanMessage(content=[
        {"type": "text", "text": texto},
        {"type": "image", "base64": foto_a_base64(ruta), "mime_type": mime_type or "image/jpeg"},
    ])

# Prueba rápida: solo corre si ejecuto ESTE archivo directamente
if __name__ == "__main__":
    mensaje = crear_mensaje_con_foto("foto.jpg", "¿Que ingredientes ves?")
    print("Tipo de imagen:", mensaje.content[1]["mime_type"])
    print("Inicio del base64:", mensaje.content[1]["base64"][:40], "...")