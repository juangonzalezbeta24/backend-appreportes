# backend/main.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader, PdfWriter
import io
import os
from utils.firma_pdf import agregar_firma
from datetime import datetime



app = FastAPI(title="API MtoPreventivo PDF")

# CORS: ajusta allow_origins para producción (no dejar "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción define explícitamente, p.e. ["http://mi-front.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelo con muchos campos, todos opcionales para evitar fallos si el frontend no envía alguno
class MtoPreventivo(BaseModel):
    # Información de la cuenta
    cuenta: Optional[str] = ""
    contacto: Optional[str] = ""
    cargo: Optional[str] = ""
    celular: Optional[str] = ""
    correo: Optional[str] = ""
    ciudad: Optional[str] = ""
    direccion: Optional[str] = ""
    ubicacion: Optional[str] = ""

    # Información del servicio
    orden: Optional[str] = ""
    fechaInicio: Optional[str] = ""
    fechaFin: Optional[str] = ""
    tecnico: Optional[str] = ""

    # Información general del equipo
    producto: Optional[str] = ""
    estadoInicial: Optional[str] = ""
    alarmas: Optional[str] = ""
    inspeccion: Optional[str] = ""
    estadoFinal: Optional[str] = ""

    # Características técnicas
    marca: Optional[str] = ""
    modelo: Optional[str] = ""
    serie: Optional[str] = ""
    potencia: Optional[str] = ""

    # Parámetros eléctricos (entrada)
    VAB: Optional[str] = ""
    VAN: Optional[str] = ""
    IA: Optional[str] = ""
    VAC: Optional[str] = ""
    VBN: Optional[str] = ""
    IB: Optional[str] = ""
    VBC: Optional[str] = ""
    VCN: Optional[str] = ""
    IC: Optional[str] = ""
    VNT: Optional[str] = ""

    # Parámetros eléctricos (salida)
    VABs: Optional[str] = ""
    VANs: Optional[str] = ""
    IAs: Optional[str] = ""
    VACs: Optional[str] = ""
    VBNs: Optional[str] = ""
    IBs: Optional[str] = ""
    VBCs: Optional[str] = ""
    VCNs: Optional[str] = ""
    ICs: Optional[str] = ""
    VNTs: Optional[str] = ""
    carga: Optional[str] = ""
    Vcargador: Optional[str] = ""
    Icargador: Optional[str] = ""

    # Observaciones y pendientes
    observaciones: Optional[str] = ""
    pendientes: Optional[str] = ""

    firma: Optional[str] = None


@app.post("/api/mtopreventivo")
def generar_pdf(payload: MtoPreventivo):
    try:
        # Rutas absolutas (evita problemas al ejecutar uvicorn desde otra carpeta)
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        plantilla_path = os.path.join(BASE_DIR, "plantilla_mto.pdf")
        if not os.path.exists(plantilla_path):
            raise HTTPException(status_code=500, detail=f"Plantilla no encontrada en {plantilla_path}")

        # Nombre salida con timestamp para evitar colisiones
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        salida_filename = f"reporte_mto_preventivo_{timestamp}.pdf"
        salida_path = os.path.join(BASE_DIR, salida_filename)

        # Crear PDF temporal (overlay) en memoria
        packet = io.BytesIO()
        c = canvas.Canvas(packet, pagesize=letter)
        c.setFont("Helvetica", 10)

        data = payload.dict()

        # ---------- EJEMPLO de dibujado (ajusta coordenadas a tu plantilla) ----------
        # Nota: coordenadas (x,y) tienen origen en esquina inferior izquierda

        # Información de la cuenta (ajusta x,y)
        c.drawString(100, 723, f"{data.get('cuenta','')}")
        c.drawString(250, 720, f"{data.get('correo','')}")
        c.drawString(50, 700, f"{data.get('contacto','')}")
        c.drawString(250, 700, f"{data.get('ciudad','')}")
        c.drawString(50, 680, f"{data.get('cargo','')}")
        c.drawString(250, 680, f"{data.get('direccion','')}")
        c.drawString(50, 660, f"{data.get('celular','')}")
        c.drawString(250, 660, f"{data.get('ubicacion','')}")

        # Información del servicio
        c.drawString(50, 630, f"{data.get('orden','')}")
        c.drawString(50, 612, f"{data.get('fechaInicio','')}")
        c.drawString(50, 594, f"{data.get('fechaFin','')}")
        c.drawString(50, 576, f"{data.get('tecnico','')}")

        # Información general del equipo
        c.drawString(330, 630, f"{data.get('producto','')}")
        c.drawString(330, 612, f"{data.get('estadoInicial','')}")
        c.drawString(330, 594, f"{data.get('alarmas','')}")
        c.drawString(330, 576, f"{data.get('inspeccion','')}")
        c.drawString(330, 558, f"{data.get('estadoFinal','')}")

        # Características técnicas
        c.drawString(50, 540, f"{data.get('marca','')}")
        c.drawString(50, 522, f"{data.get('modelo','')}")
        c.drawString(50, 504, f"{data.get('serie','')}")
        c.drawString(50, 486, f"{data.get('potencia','')}")

        # Parámetros de entrada (ejemplo de columna)
        c.drawString(240, 540, f"{data.get('VAB','')}")
        c.drawString(290, 540, f"{data.get('VAN','')}")
        c.drawString(340, 540, f"{data.get('IA','')}")
        c.drawString(240, 522, f"{data.get('VAC','')}")
        c.drawString(290, 522, f"{data.get('VBN','')}")
        c.drawString(340, 522, f"{data.get('IB','')}")
        c.drawString(240, 504, f"{data.get('VBC','')}")
        c.drawString(290, 504, f"{data.get('VCN','')}")
        c.drawString(340, 504, f"{data.get('IC','')}")
        c.drawString(240, 486, f"{data.get('VNT','')}")

        # Parámetros de salida (ejemplo)
        c.drawString(420, 540, f"{data.get('VABs','')}")
        c.drawString(470, 540, f"{data.get('VANs','')}")
        c.drawString(520, 540, f"{data.get('IAs','')}")
        c.drawString(420, 522, f"{data.get('VACs','')}")
        c.drawString(470, 522, f"{data.get('VBNs','')}")
        c.drawString(520, 522, f"{data.get('IBs','')}")
        c.drawString(420, 504, f"{data.get('VBCs','')}")
        c.drawString(470, 504, f"{data.get('VCNs','')}")
        c.drawString(520, 504, f"{data.get('ICs','')}")
        c.drawString(420, 486, f"{data.get('VNTs','')}")
        c.drawString(420, 468, f"{data.get('carga','')}")
        c.drawString(420, 450, f"{data.get('Vcargador','')}")
        c.drawString(500, 450, f"{data.get('Icargador','')}")

        # Observaciones y pendientes: multi-line (ajusta ancho)
        text_obs = c.beginText(50, 430)
        text_obs.setFont("Helvetica", 10)
        obs = data.get("observaciones", "")
        for line in str(obs).splitlines():
            text_obs.textLine(line)
        c.drawText(text_obs)

        text_pen = c.beginText(330, 430)
        text_pen.setFont("Helvetica", 10)
        pen = data.get("pendientes", "")
        for line in str(pen).splitlines():
            text_pen.textLine(line)
        c.drawText(text_pen)
        # -------------------------------------------------------------------------

        #if data.firma:
          #agregar_firma(c, data.firma, x=400, y=100, width=150, height=70)

        firma = data.get("firma")
        if firma:
            agregar_firma(c, firma, x=400, y=100, width=150, height=70)




        c.save()
        packet.seek(0)

        # Leer la plantilla base y el overlay generado
        existing_pdf = PdfReader(open(plantilla_path, "rb"))
        overlay_pdf = PdfReader(packet)
        output = PdfWriter()

        # Combinar: por cada página de la plantilla, fusionar la correspondiente del overlay
        for i, page in enumerate(existing_pdf.pages):
            # Use overlay page i si existe, si no usa la primera overlay page
            overlay_page = overlay_pdf.pages[i] if i < len(overlay_pdf.pages) else (overlay_pdf.pages[0] if len(overlay_pdf.pages) > 0 else None)
            if overlay_page:
                page.merge_page(overlay_page)
            output.add_page(page)

        # Guardar el PDF final en disco
        with open(salida_path, "wb") as f:
            output.write(f)

        # Devolver el archivo al cliente
        return FileResponse(salida_path, media_type="application/pdf", filename=os.path.basename(salida_path))

    except HTTPException:
        raise
    except Exception as e:
        # Log en consola para depuración
        print("ERROR al generar PDF:", e)
        raise HTTPException(status_code=500, detail="Error interno al generar PDF")
