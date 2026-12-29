import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
import base64
import os
from PIL import Image
import laspy
from stl import mesh
import fitz  # PyMuPDF

st.set_page_config(
    page_title="Eduardo's Portfolio",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS da página
st.markdown("""
    <style>
    /* 1. ESCONDER A FAIXA PRETA DO TOPO DO STREAMLIT */
    [data-testid="stHeader"] {
        display: none !important;
    }
    
    /* 2. FUNDO GERAL DA PÁGINA (AZUL MARINHO MUITO ESCURO) */
    .stApp {
        background-color: #0f172a !important; 
        color: #f8fafc !important; 
    }
    
    /* 3. HEADER AZUL (Hero Section) */
    .hero-section {
        background-color: #1e3a8a;
        padding: 3rem 2rem;
        border-radius: 0 0 20px 20px;
        color: white;
        margin-top: -3rem;
        margin-bottom: 2rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    }
    .hero-section h1, .hero-section h3, .hero-section p {
        color: white !important;
    }
    
    /* 4. ESTILO DOS CARDS (Azul Ardósia Escuro) */
    .custom-card {
        background-color: #1e293b !important;
        border-radius: 15px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        margin-bottom: 1rem;
        transition: transform 0.2s, box-shadow 0.2s;
        color: #f8fafc;
    }
    .custom-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 15px rgba(0,0,0,0.5);
    }
    
    /* Card que recebe botão do Streamlit por baixo */
    .custom-card-com-botao {
        background-color: #1e293b !important;
        border-radius: 15px;
        padding: 15px 15px 52px 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        margin-bottom: 0px;
        color: #f8fafc;
        transition: transform 0.2s, box-shadow 0.2s;
        height: 455px !important;
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
    }

    /* Garante que títulos de 1 ou 2 linhas ocupem exatamente a mesma altura */
    .custom-card-com-botao h4 {
        min-height: 70px !important;
        padding: 0 !important;
        margin: 8px 0 12px 0 !important;
        line-height: 1.3 !important;
    }

    .custom-card-com-botao p {
        margin: 0 !important;
    }

    /* Sobe APENAS o card e o botão da coluna onde o mouse está */
    div[data-testid="stColumn"]:has(.custom-card-com-botao:hover) .custom-card-com-botao,
    div[data-testid="stColumn"]:has(div.stButton:hover) .custom-card-com-botao {
        transform: translateY(-5px);
        box-shadow: 0 10px 15px rgba(0,0,0,0.5);
    }

    div[data-testid="stColumn"]:has(.custom-card-com-botao:hover) div.stButton,
    div[data-testid="stColumn"]:has(div.stButton:hover) div.stButton {
        transform: translateY(-5px);
    }

    /* 5. CORES DAS ABAS PARA LIGAR COM O MODO ESCURO */
    div[data-baseweb="tab-list"] {
        background-color: transparent;
        justify-content: center;
        gap: 2rem;
    }

    /* MENU DE NAVEGAÇÃO SOB DEMANDA (Barra com fundo escuro) */
    .st-key-menu_navegacao div[role="radiogroup"] {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 0.75rem;
        background-color: rgba(15, 23, 42, 0.90) !important;
        backdrop-filter: blur(10px);
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 10px 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
        flex-wrap: wrap;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"] {
        background-color: rgba(30, 41, 59, 0.75);
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 6px 14px !important;
        margin: 0 !important;
        transition: all 0.2s ease;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"] > div:first-child {
        display: none !important; /* Esconde a bolinha do radio */
    }
    .st-key-menu_navegacao label[data-baseweb="radio"] p {
        font-size: 1rem !important;
        font-weight: 600 !important;
        color: #cbd5e1 !important;
        margin: 0 !important;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"]:hover {
        background-color: rgba(51, 65, 85, 0.95);
        border-color: #475569;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"]:hover p {
        color: #ffffff !important;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"]:has(input:checked) {
        background-color: rgba(56, 189, 248, 0.18) !important;
        border: 1px solid #38bdf8 !important;
    }
    .st-key-menu_navegacao label[data-baseweb="radio"]:has(input:checked) p {
        color: #38bdf8 !important;
    }

    /* 6. BOTÃO "VER DETALHES" IDÊNTICO AO ORIGINAL E DENTRO DO CARD */
    div.stButton {
        margin-top: -46px !important;
        margin-left: 15px !important;
        margin-bottom: 25px !important;
        position: relative;
        z-index: 10;
        transition: transform 0.2s;
    }
    div.stButton > button {
        background-color: #f1f5f9 !important;
        color: #3b82f6 !important;
        border: none !important;
        border-radius: 5px !important;
        padding: 5px 10px !important;
        font-size: 0.8rem !important;
        font-weight: 400 !important;
        min-height: 0px !important;
        height: auto !important;
        width: auto !important;
        line-height: 1.2 !important;
        box-shadow: none !important;
    }
    div.stButton > button:hover {
        background-color: #e2e8f0 !important;
        color: #2563eb !important;
    }
    div.stButton > button p {
        font-size: 0.8rem !important;
        color: #3b82f6 !important;
        margin: 0 !important;
    }

    /* 7. ESTILO DO MODAL POP-UP (Mantém só a barra interna do PDF) */
    div[data-testid="stDialog"] div[role="dialog"] {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border-radius: 15px !important;
        border: 1px solid #334155 !important;
        width: 90vw !important;
        max-width: 1000px !important;
        overflow: hidden !important;
    }
    div[data-testid="stDialog"] [data-testid="stDialogBody"] {
        overflow: hidden !important;
        padding-bottom: 0.5rem !important;
    }

    /* 8. ADAPTAÇÃO PARA CELULAR (Telas até 768px) */
    @media (max-width: 768px) {
        /* Corrige o bug de zoom/travamento do fundo fixo no celular */
        .stApp {
            background-attachment: scroll !important;
        }

        /* Cabeçalho: empilha foto em cima do texto e centraliza tudo */
        .hero-section {
            padding: 2rem 1rem !important;
            margin-top: -2rem !important;
            margin-bottom: 1rem !important;
        }
        .hero-section > div {
            flex-direction: column !important;
            text-align: center !important;
            gap: 1rem !important;
        }
        .hero-section img {
            width: 95px !important;
            height: 95px !important;
        }
        .hero-section h1 {
            font-size: 1.75rem !important;
        }
        .hero-section h3 {
            font-size: 1.05rem !important;
        }
        /* Botões Contact, Curriculum e LinkedIn centralizados e quebrando linha se precisar */
        .hero-section > div > div:last-child > div {
            justify-content: center !important;
            flex-wrap: wrap !important;
            gap: 0.6rem !important;
        }

        /* Menu de navegação mais compacto no celular */
        .st-key-menu_navegacao div[role="radiogroup"] {
            gap: 0.4rem !important;
            padding-bottom: 8px !important;
            margin-bottom: 1rem !important;
        }
        .st-key-menu_navegacao label[data-baseweb="radio"] p {
            font-size: 0.85rem !important;
            padding: 5px 8px !important;
        }

        /* Cards de Past Projects com altura automática para não cortar texto */
        .custom-card-com-botao {
            height: auto !important;
            padding: 14px 14px 55px 14px !important;
        }
        .custom-card-com-botao h4 {
            min-height: auto !important;
        }

        /* Pop-up de PDF aproveitando quase toda a largura da tela */
        div[data-testid="stDialog"] div[role="dialog"] {
            width: 96vw !important;
            max-width: 96vw !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def gerar_preview_pdf(caminho_pdf):
    if os.path.exists(caminho_pdf):
        try:
            doc = fitz.open(caminho_pdf)
            pagina = doc.load_page(0)
            # Escala 0.8 + JPEG qualidade 75: ideal para cards de 200px de altura
            pix = pagina.get_pixmap(matrix=fitz.Matrix(0.8, 0.8), alpha=False)
            img_b64 = base64.b64encode(pix.tobytes("jpeg", jpg_quality=75)).decode("utf-8")
            doc.close()
            return f"data:image/jpeg;base64,{img_b64}"
        except Exception:
            pass
    return "https://placehold.co/400x250/1e3a8a/ffffff?text=Project"

@st.cache_data
def carregar_imagem_fundo(caminho_imagem):
    if os.path.exists(caminho_imagem):
        try:
            with open(caminho_imagem, "rb") as img_file:
                img_b64 = base64.b64encode(img_file.read()).decode("utf-8")
            ext = os.path.splitext(caminho_imagem)[1].lower().replace(".", "")
            if ext == "jpg":
                ext = "jpeg"
            return f"data:image/{ext};base64,{img_b64}"
        except Exception:
            pass
    return ""

CAMINHO_FUNDO_GERAL = "Data/Images/fundo_geral.jpg"
img_geral_b64 = carregar_imagem_fundo(CAMINHO_FUNDO_GERAL)

if img_geral_b64:
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: linear-gradient(rgba(15, 23, 42, 0.78), rgba(15, 23, 42, 0.85)), url("{img_geral_b64}") !important;
            background-size: cover !important;
            background-position: center center !important;
            background-attachment: fixed !important;
            background-repeat: no-repeat !important;
        }}
        </style>
    """, unsafe_allow_html=True)

@st.cache_data
def renderizar_paginas_pdf_popup(caminho_pdf):
    doc = fitz.open(caminho_pdf)
    imagens_html = ""
    for num_pagina in range(len(doc)):
        pagina = doc.load_page(num_pagina)
        pix = pagina.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
        img_b64 = base64.b64encode(pix.tobytes("jpeg", jpg_quality=80)).decode("utf-8")
        imagens_html += f'<img src="data:image/jpeg;base64,{img_b64}" loading="lazy" style="width: 75%; height: auto; border-radius: 6px; box-shadow: 0 8px 25px rgba(0,0,0,0.6); margin-bottom: 24px; display: block;" />'
    doc.close()
    return imagens_html

@st.dialog("📄 Project Details - Full Summary", width="large")
def abrir_popup_pdf(caminho_pdf, titulo=""):
    if titulo:
        st.markdown(f"<h4 style='margin-top: -10px; color: #38bdf8;'>{titulo}</h4>", unsafe_allow_html=True)
    if not os.path.exists(caminho_pdf):
        st.error(f"PDF file not found at:\n`{caminho_pdf}`")
        return
    try:
        imagens_html = renderizar_paginas_pdf_popup(caminho_pdf)

        html_viewer = """
        <!DOCTYPE html>
        <html>
        <head>
            <script src="https://unpkg.com/@panzoom/panzoom@4.5.1/dist/panzoom.min.js"></script>
            <style>
                body, html { margin: 0; padding: 0; background-color: #0f172a; border-radius: 10px; overflow: hidden; font-family: sans-serif; }
                #viewport { width: 100%; height: 550px; overflow-y: auto !important; overflow-x: hidden; box-sizing: border-box; }
                #viewport::-webkit-scrollbar { width: 12px; }
                #viewport::-webkit-scrollbar-track { background: #0f172a; border-radius: 0 10px 10px 0; }
                #viewport::-webkit-scrollbar-thumb { background: #475569; border-radius: 6px; border: 2px solid #0f172a; }
                #viewport::-webkit-scrollbar-thumb:hover { background: #38bdf8; }
                #zoom-container { display: flex; flex-direction: column; align-items: center; justify-content: flex-start; width: 100%; padding: 25px 0; transform-origin: center top; }
                .dica-zoom { position: fixed; bottom: 12px; left: 15px; background: rgba(30, 41, 59, 0.9); color: #94a3b8; padding: 6px 12px; border-radius: 6px; font-size: 12px; pointer-events: none; border: 1px solid #334155; z-index: 99; }
                .btn-reset { position: fixed; bottom: 12px; right: 25px; background: #2563eb; color: white; border: none; padding: 6px 14px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer; z-index: 99; }
                .btn-reset:hover { background: #3b82f6; }
            </style>
        </head>
        <body>
            <div class="dica-zoom">💡 Scroll to browse pages | Ctrl + Scroll (or pinch) to Zoom | Drag to pan</div>
            <button class="btn-reset" id="reset-btn">Reset View</button>
            <div id="viewport">
                <div id="zoom-container">__IMAGENS_PDF__</div>
            </div>
            <script>
                const elem = document.getElementById('zoom-container');
                const viewport = document.getElementById('viewport');
                const panzoom = Panzoom(elem, { maxScale: 6, minScale: 0.5, step: 1.5, contain: false, canvas: false, overflow: 'auto'});
                viewport.addEventListener('wheel', function(event) {
                    if (event.ctrlKey) {
                        event.preventDefault();
                        const fatorSensibilidade = Math.abs(event.deltaY) < 15 ? 1.5 : 0.7;
                        panzoom.zoomWithWheel(event, { step: fatorSensibilidade });
                    }
                }, { passive: false });
                document.getElementById('reset-btn').addEventListener('click', () => {
                    panzoom.reset();
                    viewport.scrollTop = 0;
                });
            </script>
        </body>
        </html>
        """.replace("__IMAGENS_PDF__", imagens_html)
        components.html(html_viewer, height=555, scrolling=False)
    except Exception as e:
        st.error(f"Error loading PDF: {e}")


CAMINHO_BANNER_FUNDO = "Data/Images/background.jpg"
img_fundo_b64 = carregar_imagem_fundo(CAMINHO_BANNER_FUNDO)

CAMINHO_AVATAR = "Data/Images/Foto_de_perfil.jpg"
img_avatar_b64 = carregar_imagem_fundo(CAMINHO_AVATAR)

if img_avatar_b64:
    html_avatar = f'<img src="{img_avatar_b64}" style="width: 120px; height: 120px; border-radius: 50%; object-fit: cover; border: 4px solid #bfdbfe; display: block;">'
else:
    html_avatar = '<div style="width: 120px; height: 120px; background-color: #93c5fd; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 3rem; color: #1e3a8a; font-weight: bold; border: 4px solid #bfdbfe;">E</div>'

if img_fundo_b64:
    estilo_fundo_hero = f"background-image: linear-gradient(rgba(15, 23, 42, 0.55), rgba(30, 58, 138, 0.70)), url('{img_fundo_b64}'); background-size: cover; background-position: center center; background-repeat: no-repeat;"
else:
    estilo_fundo_hero = "background-color: #1e3a8a;"

def extrair_paginas_com_links(caminho_pdf, escala=1.8, qualidade=85, largura="100%", margem_baixo="16px"):
    import html
    doc = fitz.open(caminho_pdf)
    blocos_html = ""
    for num_pagina in range(len(doc)):
        pagina = doc.load_page(num_pagina)
        rect_pagina = pagina.rect
        pix = pagina.get_pixmap(matrix=fitz.Matrix(escala, escala), alpha=False)
        img_b64 = base64.b64encode(pix.tobytes("jpeg", jpg_quality=qualidade)).decode("utf-8")

        links_html = ""
        for link in pagina.get_links():
            uri = link.get("uri")
            if uri and rect_pagina.width > 0 and rect_pagina.height > 0:
                r = link["from"]
                left = (r.x0 / rect_pagina.width) * 100
                top = (r.y0 / rect_pagina.height) * 100
                width = ((r.x1 - r.x0) / rect_pagina.width) * 100
                height = ((r.y1 - r.y0) / rect_pagina.height) * 100
                uri_segura = html.escape(uri, quote=True)
                links_html += (
                    f'<a href="{uri_segura}" target="_blank" rel="noopener noreferrer" '
                    f'class="panzoom-exclude pdf-link" title="{uri_segura}" '
                    f'style="position: absolute; left: {left:.3f}%; top: {top:.3f}%; '
                    f'width: {width:.3f}%; height: {height:.3f}%; z-index: 15; display: block;"></a>'
                )

        blocos_html += (
            f'<div style="position: relative; width: {largura}; margin-bottom: {margem_baixo};">'
            f'<img src="data:image/jpeg;base64,{img_b64}" loading="lazy" '
            f'style="width: 100%; height: auto; border-radius: 6px; '
            f'box-shadow: 0 8px 25px rgba(0,0,0,0.6); display: block;" />'
            f'{links_html}'
            f'</div>'
        )
    doc.close()
    return blocos_html

@st.cache_data
def carregar_cv_html(pasta_cv="Data/CV"):
    if not os.path.exists(pasta_cv):
        return "<p style='color: #f87171;'>Folder not found: Data/CV</p>"
    
    pdfs = sorted([f for f in os.listdir(pasta_cv) if f.lower().endswith(".pdf")])
    if not pdfs:
        return "<p style='color: #f87171;'>No PDF file found inside Data/CV.</p>"
    
    caminho_cv = os.path.join(pasta_cv, pdfs[0])
    try:
        return extrair_paginas_com_links(caminho_cv, escala=1.8, qualidade=85, largura="100%", margem_baixo="16px")
    except Exception as e:
        return f"<p style='color: #f87171;'>Error loading CV: {e}</p>"

cv_imagens_html = carregar_cv_html("Data/CV")

st.markdown(f"""
<style>
    #toggle-contact, #toggle-cv {{ display: none; }}
    .contact-modal-overlay, .cv-modal-overlay {{
        display: none;
        position: fixed;
        inset: 0;
        background: rgba(0, 0, 0, 0.72);
        backdrop-filter: blur(4px);
        z-index: 999999;
        align-items: center;
        justify-content: center;
    }}
    #toggle-contact:checked ~ .contact-modal-overlay {{ display: flex; }}
    #toggle-cv:checked ~ .cv-modal-overlay {{ display: flex; }}

    .contact-modal-box {{
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 15px;
        padding: 24px;
        width: 90%;
        max-width: 440px;
        color: #f8fafc;
        box-shadow: 0 20px 50px rgba(0,0,0,0.6);
        position: relative;
    }}
    .cv-modal-box {{
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 15px;
        padding: 20px;
        width: 92vw;
        max-width: 850px;
        max-height: 88vh;
        color: #f8fafc;
        box-shadow: 0 20px 50px rgba(0,0,0,0.7);
        position: relative;
        display: flex;
        flex-direction: column;
    }}
    .cv-modal-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-right: 36px;
        margin-bottom: 12px;
    }}
    .cv-scroll-area {{
        overflow-y: auto;
        max-height: 74vh;
        background-color: #0f172a;
        border-radius: 10px;
        padding: 16px;
        border: 1px solid #334155;
    }}
    .cv-scroll-area::-webkit-scrollbar {{ width: 10px; }}
    .cv-scroll-area::-webkit-scrollbar-track {{ background: #0f172a; border-radius: 8px; }}
    .cv-scroll-area::-webkit-scrollbar-thumb {{ background: #475569; border-radius: 6px; }}
    .cv-scroll-area::-webkit-scrollbar-thumb:hover {{ background: #38bdf8; }}

    .contact-close-btn {{
        position: absolute;
        top: 14px;
        right: 18px;
        font-size: 1.3rem;
        color: #94a3b8;
        cursor: pointer;
        font-weight: bold;
    }}
    .contact-close-btn:hover {{ color: #f8fafc; }}
</style>

<input type="checkbox" id="toggle-contact">
<input type="checkbox" id="toggle-cv">

<div class="hero-section" style="{estilo_fundo_hero}">
    <div style="display: flex; flex-direction: row; align-items: center; gap: 2rem; max-width: 1200px; margin: 0 auto;">
        <div style="flex-shrink: 0;">{html_avatar}</div>
        <div>
            <h1 style="margin: 0; font-size: 2.5rem;">Eduardo O. Toledo</h1>
            <h3 style="margin: 0.5rem 0; color: #93c5fd !important; font-weight: 400;">Forest Engineer specializing in GIS, Remote Sensing, and LiDAR</h3>
            <p style="margin-top: 1rem; max-width: 600px; opacity: 0.9;">Transforming spatial data into clear visualizations.</p>
            <div style="margin-top: 1.5rem; display: flex; gap: 1rem; align-items: center;">
                <label for="toggle-contact" style="background-color: #60a5fa; padding: 0.5rem 1.5rem; border-radius: 20px; font-weight: bold; cursor: pointer; color: #f8fafc; margin: 0;">Contact</label>
                <label for="toggle-cv" style="background-color: #60a5fa; padding: 0.5rem 1.5rem; border-radius: 20px; font-weight: bold; cursor: pointer; color: #f8fafc; margin: 0;">Resume (CV)</label>
                <a href="https://www.linkedin.com/in/eduardo-oliveira-toledo-790a4a276" target="_blank" style="background-color: #60a5fa; padding: 0.5rem 1.5rem; border-radius: 20px; font-weight: bold; cursor: pointer; text-decoration: none; color: #f8fafc;">LinkedIn</a>
            </div>
        </div>
    </div>
</div>

<div class="contact-modal-overlay">
    <div class="contact-modal-box">
        <label for="toggle-contact" class="contact-close-btn">✕</label>
        <h3 style="margin: 0 0 8px 0; color: #f8fafc;">📬 Contact</h3>
        <p style="font-size: 0.95rem; margin-bottom: 16px; color: #cbd5e1;">
            Feel free to reach out via email or phone:
        </p>
        <div style="background-color: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 14px; margin-bottom: 12px;">
            <p style="margin: 0; font-size: 0.85rem; color: #94a3b8;">📧 Email</p>
            <a href="mailto:eduardo.oliveira.toledo.4@gmail.com" style="font-size: 1rem; color: #38bdf8; text-decoration: none; font-weight: 600;">
                eduardo.oliveira.toledo.4@gmail.com
            </a>
        </div>
        <div style="background-color: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 14px;">
            <p style="margin: 0; font-size: 0.85rem; color: #94a3b8;">📱 Phone / WhatsApp</p>
            <a href="https://wa.me/5519989705330" target="_blank" style="font-size: 1rem; color: #38bdf8; text-decoration: none; font-weight: 600;">
                +55 19 98970-5330
            </a>
        </div>
    </div>
</div>

<div class="cv-modal-overlay">
    <div class="cv-modal-box">
        <label for="toggle-cv" class="contact-close-btn">✕</label>
        <div class="cv-modal-header">
            <h3 style="margin: 0; color: #f8fafc;">📄 Resume (CV)</h3>
        </div>
        <div class="cv-scroll-area">
            {cv_imagens_html}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

abas = [
    "📊 Overview",
    "🧊 LiDAR Visualization",
    "🗺️ WebGIS",
    "📁 Past Projects",
    "⛰️ Watershed",
    "🏆 Certificates",
    "🎬 Videos",
    "📸 Photos"
]

aba_ativa = st.radio(
    "Navigation",
    abas,
    horizontal=True,
    label_visibility="collapsed",
    key="menu_navegacao"
)

if aba_ativa == "📊 Overview":
    st.markdown("### Highlights")
    col1, col2, col3, col4 = st.columns(4)

    def mostrar_destaque(caminho):
        if os.path.exists(caminho):
            st.image(caminho, use_container_width=True)
        else:
            st.error(f"File not found: {caminho}")

    with col1:
        mostrar_destaque("Data/Images/summit.gif")
        mostrar_destaque("Data/Images/workshop.jpg")
        mostrar_destaque("Data/Images/upm.jpg")
    with col2:
        mostrar_destaque("Data/Images/tcc.jpeg")
        mostrar_destaque("Data/Images/vassununga.jpeg")
        mostrar_destaque("Data/Images/paisagem.jpeg")
        mostrar_destaque("Data/Images/emcampo.jpg")

    
    with col3:
        mostrar_destaque("Data/Mapas/Mapa_TCC_IPE.png")
        mostrar_destaque("Data/Images/bes.jpeg")
        mostrar_destaque("Data/Images/drones.gif")
        mostrar_destaque("Data/Images/tv.jpg")

    with col4:
        mostrar_destaque("Data/Images/patriarca_qsm.png")
        mostrar_destaque("Data/Images/dji.gif")
        mostrar_destaque("Data/Images/guaxupe.gif")

    st.markdown("---")
    st.markdown("### Area of Activity")

    import json

    # Coloque aqui as fotos de cada cidade (pode pôr 1 ou mais fotos na lista de cada local)
    dados_cidades = [
        {
            "lat": -22.7390, "lng": -47.6462,
            "name": "Piracicaba - Brazil", "tag": "ESALQ / USP",
            "descricao": "Forest Engineering Degree, UAV-LiDAR processing, 3D forest modeling, and ecological restoration projects.",
            "fotos": [carregar_imagem_fundo("Data/Images/tcc.jpeg"), carregar_imagem_fundo("Data/Images/workshop.jpg")]
        },
        {
            "lat": -23.5505, "lng": -46.6333,
            "name": "São Paulo - Brazil", "tag": "Summit",
            "descricao": "Presented: Ecological corridor modeling and spatial connectivity analysis at the MapBiomas User Summit.",
            "fotos": [carregar_imagem_fundo("Data/Images/summit.jpg")]
        },
        {
            "lat": 40.4168, "lng": -3.7038,
            "name": "Madrid - Spain", "tag": "UPM / BEPE-FAPESP",
            "descricao": "Research internship at Universidad Politécnica de Madrid applying graph theory and Conefor to model landscape connectivity.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/upm.jpg"),
                carregar_imagem_fundo("Data/Images/upm2.jpg"),
            ]
        },
        {
            "lat": 55.9533, "lng": -3.1883,
            "name": "Edinburgh - Scotland", "tag": "BES Annual Meeting",
            "descricao": "Poster presentation on ecological corridor modeling and environmental offsets at the British Ecological Society Annual Meeting.",
            "fotos": [carregar_imagem_fundo("Data/Images/bes.jpeg")]
        },
        {
            "lat": -24.5725, "lng": -49.9281,
            "name": "Piraí do Sul National Forest - Brazil", "tag": "ICMBio Volunteer",
            "descricao": "Volunteered at Piraí do Sul National Forest (Paraná), supporting conservation management, field activities, and environmental monitoring in the Atlantic Forest biome.",
            "fotos": [carregar_imagem_fundo("Data/Images/piraidosul.jpg")]
        },
        {
            "lat": -20.3494, "lng": -46.6383,
            "name": "Serra da Canastra National Park - Brazil", "tag": "ICMBio Volunteer",
            "descricao": "Volunteered at Serra da Canastra National Park (Minas Gerais), contributing to conservation initiatives, fieldwork, and biodiversity protection in the Cerrado biome.",
            "fotos": [carregar_imagem_fundo("Data/Images/canastra.jpg")]
        },
        {
            "lat": -21.7115, "lng": -47.5855,
            "name": "Vassununga State Park - Brazil", "tag": "LiDAR and 3D Print",
            "descricao": "Conducted a UAV-LiDAR and TreeQSM study of 'The Patriarch' (<i>Cariniana legalis</i>) to estimate its total volume and aboveground biomass, producing a 3D-printed model presented and delivered to the park management.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/entregapatriarca.jpeg"),
                carregar_imagem_fundo("Data/Images/impressao3d.jpeg"),
            ]
        },
        {
            "lat": -3.7319, "lng": -38.5267,
            "name": "Fortaleza - Brazil", "tag": "Upcoming Presentation",
            "descricao": "Upcoming presentation at the Brazilian Symposium on Remote Sensing (SBSR) of the study \"Traditional Allometry and Quantitative Structure Models: Contrasts in Biomass Measurement in Restored Forests\".",
            "fotos": [
                carregar_imagem_fundo("Data/Images/sbsr.jpg")
            ]
        },
        {
            "lat": -22.5325, "lng": -52.1675,
            "name": "Pontal do Paranapanema - Brazil", "tag": "IPÊ Partnership",
            "descricao": "Assisted in a research project in partnership with Instituto IPÊ (Institute for Ecological Research), conducting Terrestrial (TLS) and Aerial Laser Scanning (ALS) data analysis for forest carbon stock assessment.",
            "fotos": [
                carregar_imagem_fundo("Data/Mapas/Mapa_TCC_IPE.png")
            ]
        },
        {
            "lat": -20.4778, "lng": -49.7778,
            "name": "Cosmorama - Brazil", "tag": "Imaflora",
            "descricao": "Provided technical services in forest restoration monitoring for Imaflora (Institute of Forest and Agricultural Management and Certification), supporting field assessments and evaluation of ecological restoration progress.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/cosmorama.jpg")
            ]
        },
        {
            "lat": -21.6758, "lng": -51.3842,
            "name": "Flora Rica - Brazil", "tag": "Caminhos da Semente",
            "descricao": "Provided technical services in monitoring forest restoration implemented through direct seeding (<i>muvuca de sementes</i>) for the Caminhos da Semente initiative.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/flora_rica.jpg")
            ]
        },
        {
            "lat": -22.9292, "lng": -46.2753,
            "name": "Joanópolis - Brazil", "tag": "Da Serra Ambiental",
            "descricao": "Internship at the Da Serra Ambiental native tree nursery, working on seed collection, processing, and the delivery of native species for forest restoration projects.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/joanopolis.jpg")
            ]
        },
        {
            "lat": -21.3056, "lng": -46.7128,
            "name": "Guaxupé - Brazil", "tag": "Wingtra UAV",
            "descricao": "Conducted UAV-LiDAR and RGB aerial surveys using a Wingtra fixed-wing VTOL drone on a coffee farm for topographic analysis for coffee plot delineation and mapping of protected areas.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/guaxupe.gif"),
                carregar_imagem_fundo("Data/Images/guaxupe2.jpg"),
            ]
        },
        {
            "lat": -20.2839, "lng": -50.2464,
            "name": "Fernandópolis - Brazil", "tag": "Imaflora",
            "descricao": "Provided technical services in forest restoration monitoring for Imaflora (Institute of Forest and Agricultural Management and Certification), supporting field assessments and evaluation of ecological restoration progress.",
            "fotos": [
                carregar_imagem_fundo("Data/Images/fernandopolis.jpg"),
            ]
        },
        {
            "lat": 53.2274, "lng": -4.1293,
            "name": "Bangor - Wales, UK", "tag": "MLS Project",
            "descricao": "Ongoing research project applying Mobile Laser Scanning (MLS) for forest structural metrics, such as Leaf Area Density (LAD).",
            "fotos": [
                carregar_imagem_fundo("Data/Images/bangor.png")
            ]
        }
    ]

    # Remove caminhos vazios caso alguma foto ainda não exista na pasta
    for c in dados_cidades:
        c["fotos"] = [f for f in c["fotos"] if f]

    mapa_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.jsdelivr.net/npm/globe.gl@2.32.1/dist/globe.gl.min.js"></script>
        <style>
            body, html {
                margin: 0; padding: 0; width: 100%; height: 460px;
                background-color: transparent; overflow: hidden;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                position: relative;
            }
            #globeViz { width: 100%; height: 460px; display: flex; justify-content: center; align-items: center; }
            .scene-tooltip { background: transparent !important; border: none !important; box-shadow: none !important; padding: 0 !important; }
            @keyframes surgirPopup { 0% { opacity: 0; transform: translateY(12px) scale(0.85); } 100% { opacity: 1; transform: translateY(0) scale(1); } }
            .popup-cidade { background: rgba(15, 23, 42, 0.92); backdrop-filter: blur(8px); border: 1px solid #38bdf8; border-radius: 12px; padding: 12px 16px; color: #f8fafc; width: 260px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.6), 0 0 15px rgba(56, 189, 248, 0.25); animation: surgirPopup 0.25s cubic-bezier(0.16, 1, 0.3, 1) forwards; pointer-events: none; }
            .popup-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
            .popup-titulo { font-size: 1rem; font-weight: 700; color: #38bdf8; margin: 0; }
            .popup-tag { background: rgba(56, 189, 248, 0.15); color: #93c5fd; font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; font-weight: 600; }
            .popup-divisor { height: 2px; width: 35px; background-color: #2563eb; margin-bottom: 8px; }
            .popup-texto { font-size: 0.82rem; color: #cbd5e1; line-height: 1.45; margin: 0; white-space: normal; }

            /* Painel de fotos na direita */
            #painel-fotos {
                position: absolute;
                right: 16px;
                top: 50%;
                transform: translateY(-50%) translateX(20px);
                width: 280px;
                max-height: 530px;
                background: rgba(15, 23, 42, 0.92);
                backdrop-filter: blur(10px);
                border: 1px solid #38bdf8;
                border-radius: 14px;
                padding: 12px;
                box-shadow: 0 12px 30px rgba(0, 0, 0, 0.65);
                opacity: 0;
                pointer-events: none;
                transition: opacity 0.25s ease, transform 0.25s ease;
                z-index: 20;
                display: flex;
                flex-direction: column;
                gap: 8px;
                overflow: hidden;
            }
            #painel-fotos.visivel {
                opacity: 1;
                transform: translateY(-50%) translateX(0);
            }
            #painel-titulo {
                font-size: 0.92rem;
                font-weight: 700;
                color: #38bdf8;
                margin: 0;
            }
            #painel-galeria {
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 8px;
            }
            #painel-galeria img {
                max-width: 100%;
                max-height: 220px;
                width: auto;
                height: auto;
                object-fit: contain;
                border-radius: 8px;
                border: 1px solid #334155;
            }
            #painel-galeria:has(img:nth-child(3)) img {
                max-height: 150px;
            }
        @media (max-width: 768px) {
            #painel-fotos {
                width: 180px;
                right: 8px;
                top: auto;
                bottom: 10px;
                transform: none;
                padding: 8px;
            }
            #painel-galeria img {
                max-height: 95px;
            }
        }
        </style>
    </head>
    <body>
        <div id="globeViz"></div>
        <div id="painel-fotos">
            <p id="painel-titulo"></p>
            <div id="painel-galeria"></div>
        </div>
        <script>
            const markerData = __MARKER_DATA__;
            const container = document.getElementById('globeViz');
            const painel = document.getElementById('painel-fotos');
            const painelTitulo = document.getElementById('painel-titulo');
            const painelGaleria = document.getElementById('painel-galeria');
            let globeInstance = null;
            let pontoHover = null;

            function atualizarPainelFotos(ponto) {
                if (ponto && ponto.fotos && ponto.fotos.length > 0) {
                    painelTitulo.textContent = '📸 ' + ponto.name;
                    painelGaleria.innerHTML = ponto.fotos
                        .map(src => `<img src="${src}" />`)
                        .join('');
                    painel.classList.add('visivel');
                } else {
                    painel.classList.remove('visivel');
                }
            }

            function initGlobe(width) {
                globeInstance = Globe()(container)
                    .globeImageUrl('https://cdn.jsdelivr.net/npm/three-globe/example/img/earth-blue-marble.jpg')
                    .backgroundColor('rgba(0,0,0,0)')
                    .pointsData(markerData)
                    .pointAltitude(d => d === pontoHover ? 0.09 : 0.04)
                    .pointColor(d => d === pontoHover ? '#38bdf8' : '#3b82f6')
                    .pointRadius(d => d === pontoHover ? 0.65 : 0.45)
                    .pointsTransitionDuration(250)
                    .pointLabel(d => `<div class="popup-cidade"><div class="popup-header"><h4 class="popup-titulo">📍 ${d.name}</h4><span class="popup-tag">${d.tag}</span></div><div class="popup-divisor"></div><p class="popup-texto">${d.descricao}</p></div>`)
                    .onPointHover(hoverPoint => {
                        pontoHover = hoverPoint;
                        container.style.cursor = hoverPoint ? 'pointer' : 'grab';
                        atualizarPainelFotos(hoverPoint);
                        globeInstance.pointAltitude(globeInstance.pointAltitude()).pointColor(globeInstance.pointColor()).pointRadius(globeInstance.pointRadius());
                    })
                    .width(width)
                    .height(460);
                globeInstance.pointOfView({ lat: -18, lng: -48, altitude: 1.4 }, 1000);
                globeInstance.controls().enableZoom = true;
                globeInstance.controls().minDistance = 100;
                globeInstance.controls().maxDistance = 300;
            }
            const observer = new ResizeObserver(entries => {
                for (let entry of entries) {
                    const width = entry.contentRect.width;
                    if (width > 0) {
                        if (!globeInstance) initGlobe(width);
                        else globeInstance.width(width);
                    }
                }
            });
            observer.observe(document.body);
        </script>
    </body>
    </html>
    """.replace("__MARKER_DATA__", json.dumps(dados_cidades))

    components.html(mapa_html, height=460)

if aba_ativa == "🧊 LiDAR Visualization":
    st.markdown("### LiDAR Visualization")
    
    @st.cache_data
    def carregar_lidar_otimizado(caminho_arquivo=None, max_pontos=50000):
        import laspy
        import numpy as np
        if caminho_arquivo and os.path.exists(caminho_arquivo):
            try:
                las = laspy.read(caminho_arquivo)
                pontos = np.vstack((las.x, las.y, las.z)).transpose()
                z_elevacao = las.z
                
                mask_folhas = np.zeros(len(pontos), dtype=bool)
                achou_dim = False
                
                dim_names = [d.name.lower() for d in las.point_format.dimensions]
                if 'wood' in dim_names:
                    mask_folhas = (las['wood'] == 0)
                    achou_dim = True
                elif 'foliage' in dim_names:
                    mask_folhas = (las['foliage'] > 0)
                    achou_dim = True
                
                if not achou_dim:
                    try:
                        classes = las.classification
                        classes_unicas = np.unique(classes)
                        if len(classes_unicas) >= 2:
                            c1, c2 = classes_unicas[0], classes_unicas[1]
                            z_c1 = np.mean(z_elevacao[classes == c1])
                            z_c2 = np.mean(z_elevacao[classes == c2])
                            
                            if z_c1 > z_c2:
                                mask_folhas = (classes == c1)
                            else:
                                mask_folhas = (classes == c2)
                    except:
                        pass
                        
                if len(pontos) > max_pontos:
                    indices = np.random.choice(len(pontos), max_pontos, replace=False)
                    x, y, z = pontos[indices, 0], pontos[indices, 1], pontos[indices, 2]
                    cor = z_elevacao[indices]
                    mask_folhas = mask_folhas[indices]
                else:
                    x, y, z = pontos[:, 0], pontos[:, 1], pontos[:, 2]
                    cor = z_elevacao
                    
                x = x - np.mean(x)
                y = y - np.mean(y)
                z = z - np.min(z)
                
                return x, y, z, cor, mask_folhas
            except Exception as e:
                st.error(f"Error reading LiDAR file: {e}")
                
        x = np.random.uniform(-50, 50, max_pontos)
        y = np.random.uniform(-50, 50, max_pontos)
        z = (np.sin(x * 0.1) * 8) + (np.cos(y * 0.1) * 8) + np.random.normal(0, 0.5, max_pontos)
        return x, y, z, z, np.ones(max_pontos, dtype=bool)

    @st.cache_data
    def carregar_obj_otimizado(caminho_arquivo=None):
        import trimesh
        import numpy as np
        import os
        if caminho_arquivo and os.path.exists(caminho_arquivo):
            try:
                malha = trimesh.load(caminho_arquivo, force='mesh')
                x = malha.vertices[:, 0] - np.mean(malha.vertices[:, 0])
                y = malha.vertices[:, 1] - np.mean(malha.vertices[:, 1])
                z = malha.vertices[:, 2] - np.min(malha.vertices[:, 2])
                i = malha.faces[:, 0]
                j = malha.faces[:, 1]
                k = malha.faces[:, 2]
                return x, y, z, i, j, k, z
            except Exception as e:
                st.error(f"Error processing OBJ mesh: {e}")
        else:
            if caminho_arquivo:
                st.warning(f"⚠️ File not found: {caminho_arquivo}")
        x_sim = np.array([0, -10, 10, 10, -10, 0, 0, 0])
        y_sim = np.array([0, -10, -10, 10, 10, -10, 10, 0])
        z_sim = np.array([15, 0, 0, 0, 0, 0, 0, 0])
        i_sim = np.array([0, 0, 0, 0, 1])
        j_sim = np.array([1, 2, 3, 4, 2])
        k_sim = np.array([2, 3, 4, 1, 3])
        return x_sim, y_sim, z_sim, i_sim, j_sim, k_sim, z_sim

    tipo_dado = st.radio("Select the view type:", ["Point Cloud (.laz / .las)", "QSM Model (.obj)"], horizontal=True)
    
    col_3d, col_texto = st.columns([2.2, 1], gap="medium")
    
    with col_texto:
        if tipo_dado == "Point Cloud (.laz / .las)":
            estilo_caixa = "box-sizing: border-box; height: 510px; margin-top: 42px; overflow-y: auto; padding: 25px; border: 1px solid #334155; background-color: #1e293b; border-radius: 15px; color: #e2e8f0;"
        else:
            estilo_caixa = "box-sizing: border-box; height: 550px; margin-top: 0px; overflow-y: auto; padding: 25px; border: 1px solid #334155; background-color: #1e293b; border-radius: 15px; color: #e2e8f0;"
            
        st.markdown(f'<div style="{estilo_caixa}"><p style="text-align: justify; font-size: 0.92em; line-height: 1.6; margin-top: 0;">High resolution <b>Light Detection and Ranging (LiDAR)</b> via Terrestrial Laser Scanning (TLS) enables the precise capture of complex forest structures. This system generates dense point clouds that represent the exact geometry of individual trees.</p><p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">Point cloud processing workflows in R and Python begin with ground filtering and semantic segmentation to separate woody components from foliage. Next, instance segmentation is applied to isolate individual trees from the surrounding stand.</p><p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">Using the isolated woody point clouds, Quantitative Structure Models (QSM) reconstruct each tree by fitting a series of connected cylinders that represent the geometry and branching topology of the trunk and limbs.</p><p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">From this cylindrical reconstruction, total woody volume is directly calculated. Combined with wood density, these volumetric measurements allow for non-destructive estimates of aboveground biomass (AGB) and carbon stocks.</p></div>', unsafe_allow_html=True)

    with col_3d:
        camara_fixa = dict(
            eye=dict(x=2.4, y=2.4, z=0.8), 
            center=dict(x=0, y=0, z=-0.1)
        )

        if tipo_dado == "Point Cloud (.laz / .las)":
            mostrar_folhas = st.toggle("Show Foliage", value=True)
            
            ARQUIVO_LAS = "Data/LiDAR/Tree_43.laz"
            x_vals, y_vals, z_vals, cores_vals, mask_f = carregar_lidar_otimizado(ARQUIVO_LAS)
            
            fig_3d = go.Figure()
            mask_m = ~mask_f
            
            if np.any(mask_m):
                fig_3d.add_trace(go.Scatter3d(
                    x=x_vals[mask_m], y=y_vals[mask_m], z=z_vals[mask_m],
                    mode='markers', marker=dict(size=2.5, color='#d97706', opacity=1.0),
                    name='Wood'
                ))
            
            if np.any(mask_f) and mostrar_folhas:
                fig_3d.add_trace(go.Scatter3d(
                    x=x_vals[mask_f], y=y_vals[mask_f], z=z_vals[mask_f],
                    mode='markers', marker=dict(size=1.5, color='#4ade80', opacity=0.7),
                    name='Foliage'
                ))
                
            if not np.any(mask_m) and not np.any(mask_f):
                fig_3d.add_trace(go.Scatter3d(x=x_vals, y=y_vals, z=z_vals, mode='markers', marker=dict(size=1.5, color=cores_vals, colorscale='Blues', opacity=0.8), name='Tree'))
            
            fig_3d.update_layout(
                height=510, margin=dict(l=0, r=0, b=0, t=0), paper_bgcolor='#1e293b', 
                scene=dict(aspectmode='manual', aspectratio=dict(x=1, y=1, z=1.8), camera=camara_fixa),
                showlegend=False 
            )
            st.plotly_chart(fig_3d, use_container_width=True, height=510, key="plot_nuvem_classificada")
            
        else:
            ARQUIVO_OBJ = "Data/Obj/tree_43.obj"
            x_s, y_s, z_s, i_s, j_s, k_s, cor_s = carregar_obj_otimizado(ARQUIVO_OBJ)
            fig_obj = go.Figure(data=[go.Mesh3d(x=x_s, y=y_s, z=z_s, i=i_s, j=j_s, k=k_s, color='lightpink', opacity=0.8)])
            fig_obj.update_layout(height=550, margin=dict(l=0, r=0, b=0, t=0), paper_bgcolor='#1e293b', scene=dict(aspectmode='manual', aspectratio=dict(x=1, y=1, z=1.8), camera=camara_fixa))
            st.plotly_chart(fig_obj, use_container_width=True, height=550, key="plot_obj")

if aba_ativa == "🗺️ WebGIS":
    st.markdown("### Interactive WebGIS")
    st.write("Explore the interactive maps and spatial analyses directly in the interface below:")
    
    codigo_mapa = """
    <!DOCTYPE html>
    <html>
    <head><style>body { margin: 0; padding: 0; background-color: transparent; } </style></head>
    <body>
        <iframe id="mapa-netlify" width="100%" height="620" style="border:none; border-radius: 15px;"></iframe>
        <script>
            const iframe = document.getElementById('mapa-netlify');
            const observer = new ResizeObserver(entries => {
                for (let entry of entries) {
                    if (entry.contentRect.width > 0 && !iframe.src) {
                        iframe.src = "https://sitio-angatu.netlify.app/";
                    }
                }
            });
            observer.observe(document.body);
        </script>
    </body>
    </html>
    """
    components.html(codigo_mapa, height=640)

if aba_ativa == "📁 Past Projects":
    st.markdown("### Past Projects")

    CAMINHO_PDF_BES = "Data/Projects summary/BANNER_BES.pdf"
    CAMINHO_PDF_SIICUSP = "Data/Projects summary/Apresentacao_Oral_SIICUSP.pdf"
    CAMINHO_PDF_MAPBIOMAS = "Data/Projects summary/Apresentação Summit MapBiomas.pdf"
    CAMINHO_PDF_SBSR = "Data/Projects summary/Submissao_SBSR.pdf"
    CAMINHO_PDF_LARM = "Data/Projects summary/Apresentação LARM Eduardo.pdf"
    CAMINHO_PDF_ECOLOGIA = "Data/Projects summary/ecologia.pdf"

    p_col1, p_col2, p_col3 = st.columns(3)

    with p_col1:
        capa_bes = gerar_preview_pdf(CAMINHO_PDF_BES)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_bes}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">British Ecological Society (BES) Presentation</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Poster presented in Edinburgh on modeling functional ecological corridors and landscape connectivity across São Paulo State, integrating legal restoration deficits.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_topografia"):
            abrir_popup_pdf(CAMINHO_PDF_BES, "BES Annual Meeting - Poster Presentation")

    with p_col2:
        capa_siicusp = gerar_preview_pdf(CAMINHO_PDF_SIICUSP)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_siicusp}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">USP International Symposium (SIICUSP)</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Oral presentation on UAV-LiDAR and Quantitative Structure Modeling (TreeQSM) to estimate volume (255.18 m³), biomass, and carbon stock of a monumental tree.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_mdt"):
            abrir_popup_pdf(CAMINHO_PDF_SIICUSP, "34th SIICUSP - Oral Presentation")

    with p_col3:
        capa_mapbiomas = gerar_preview_pdf(CAMINHO_PDF_MAPBIOMAS)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_mapbiomas}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">MapBiomas User Summit Presentation</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Presentation on integrating native vegetation deficits into ecological corridor modeling between Protected Areas for regional-scale conservation in Brazil.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_cadastro"):
            abrir_popup_pdf(CAMINHO_PDF_MAPBIOMAS, "MapBiomas User Summit 2026")

    st.markdown("<br>", unsafe_allow_html=True)
    p_col4, p_col5, p_col6 = st.columns(3)

    with p_col4:
        capa_sbsr = gerar_preview_pdf(CAMINHO_PDF_SBSR)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_sbsr}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">Brazilian Symposium on Remote Sensing (SBSR)</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Study comparing traditional allometric equations with 3D LiDAR-based Quantitative Structure Models (QSM) for biomass estimation in restored forests.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_processamento"):
            abrir_popup_pdf(CAMINHO_PDF_SBSR, "SBSR - Allometry vs. QSM Biomass Study")

    with p_col5:
        capa_larm = gerar_preview_pdf(CAMINHO_PDF_LARM)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_larm}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">Latin American Regional Meeting (LARM / IFSA)</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Workshop covering Brazil's biomes, remote sensing fundamentals, MapBiomas Network platforms, and a case study on Atlantic Forest connectivity.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_geo"):
            abrir_popup_pdf(CAMINHO_PDF_LARM, "LARM / IFSA - Remote Sensing and MapBiomas Workshop")

    with p_col6:
        capa_ecologia = gerar_preview_pdf(CAMINHO_PDF_ECOLOGIA)
        st.markdown(f"""
        <div class="custom-card-com-botao">
            <img src="{capa_ecologia}" style="width: 100%; height: 200px; object-fit: cover; object-position: top; border-radius: 8px; margin-bottom: 10px;">
            <h4 style="margin:0;">Landscape Ecology Workshop at University of São Paulo</h4>
            <div style="height: 4px; width: 40px; background-color: #2563eb; margin: 10px 0;"></div>
            <p style="color: #94a3b8; font-size: 0.9rem;">Practical workshop at ESALQ/USP for Forest Engineering students on ecological corridor simulation and landscape connectivity using LSCorridors and Conefor.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View details →", key="btn_pdf_ecologia"):
            abrir_popup_pdf(CAMINHO_PDF_ECOLOGIA, "Landscape Ecology Workshop - ESALQ/USP")

if aba_ativa == "⛰️ Watershed":
    col_titulo, col_info = st.columns([2, 1])
    with col_titulo:
        st.markdown("### ⛰️ Digital Terrain Model (DTM) Visualization")
        st.write("Detailed topographic visualization with hydrography aligned to the terrain.")
    
    CAMINHO_MDT = "Data/Watershed/MDT_Bacia.tif"
    CAMINHO_RIOS = "Data/Watershed/Rios_Simples_Bacia.gpkg" 
    CAMINHO_NASCENTES = "Data/Watershed/Nascentes_Bacia.gpkg"

    @st.cache_data
    def processar_modelo_e_vetores(caminho_raster, cam_rios, cam_nascentes, downsample=4):
        try:
            import rasterio
            import geopandas as gpd
            import numpy as np

            with rasterio.open(caminho_raster) as src:
                z_raw = src.read(1).astype(float)
                nodata = src.nodata
                if nodata is not None:
                    z_raw[z_raw == nodata] = np.nan
                else:
                    z_raw[z_raw < -9000] = np.nan

                # Garante que a malha 3D não ultrapasse ~300x300 para não travar o navegador
                passo = max(downsample, int(np.ceil(max(z_raw.shape) / 300)))
                z_reduzido_orig = z_raw[::passo, ::passo]
                height_orig, width_orig = z_reduzido_orig.shape
                pad = 3
                z_reduzido = np.pad(z_reduzido_orig, pad_width=pad, mode='constant', constant_values=np.nan)
                
                mascara = ~np.isnan(z_reduzido)
                borda = np.copy(mascara)
                for _ in range(2):
                    temp = np.copy(borda)
                    temp[:-1, :] |= borda[1:, :]
                    temp[1:, :] |= borda[:-1, :]
                    temp[:, :-1] |= borda[:, 1:]
                    temp[:, 1:] |= borda[:, :-1]
                    temp[:-1, :-1] |= borda[1:, 1:]
                    temp[1:, 1:] |= borda[:-1, :-1]
                    temp[:-1, 1:] |= borda[1:, :-1]
                    temp[1:, :-1] |= borda[:-1, 1:]
                    borda = temp
                parede = borda & ~mascara
                z_reduzido[parede] = 0
                
                cols = np.arange(-pad * passo, (width_orig + pad) * passo, passo)
                rows = np.arange(-pad * passo, (height_orig + pad) * passo, passo)
                cols = cols[:z_reduzido.shape[1]]
                rows = rows[:z_reduzido.shape[0]]
                cols_grid, rows_grid = np.meshgrid(cols, rows)
                X, Y = src.transform * (cols_grid, rows_grid) 
                X = np.array(X)
                Y = np.array(Y)

                # Busca de elevação direto em memória (muito mais rápido que src.sample no loop)
                def pegar_elevacao(px, py):
                    try:
                        row, col = src.index(px, py)
                        if 0 <= row < z_raw.shape[0] and 0 <= col < z_raw.shape[1]:
                            val = z_raw[row, col]
                            if not np.isnan(val) and val > 0:
                                return float(val)
                    except Exception:
                        pass
                    return None

                rios_x, rios_y, rios_z = [], [], []
                if os.path.exists(cam_rios):
                    try:
                        gdf_rios = gpd.read_file(cam_rios)
                        if src.crs and gdf_rios.crs and gdf_rios.crs != src.crs:
                            gdf_rios = gdf_rios.to_crs(src.crs)
                        for geom in gdf_rios.geometry:
                            if geom is None or geom.is_empty:
                                continue
                            if geom.geom_type == 'MultiLineString':
                                linhas_geom = geom.geoms
                            elif geom.geom_type == 'LineString':
                                linhas_geom = [geom]
                            else:
                                continue
                            for linha in linhas_geom:
                                for coord in linha.coords:
                                    px, py = coord[0], coord[1]
                                    alt = pegar_elevacao(px, py)
                                    if alt is None:
                                        rios_x.append(None); rios_y.append(None); rios_z.append(None)
                                    else:
                                        rios_x.append(px); rios_y.append(py); rios_z.append(alt + 3)
                                rios_x.append(None); rios_y.append(None); rios_z.append(None)
                    except Exception as e:
                        print(f"Erro nos rios: {e}")

                nasc_x, nasc_y, nasc_z = [], [], []
                if os.path.exists(cam_nascentes):
                    try:
                        gdf_nasc = gpd.read_file(cam_nascentes)
                        if src.crs and gdf_nasc.crs and gdf_nasc.crs != src.crs:
                            gdf_nasc = gdf_nasc.to_crs(src.crs)
                        for geom in gdf_nasc.geometry:
                            if geom is None or geom.is_empty:
                                continue
                            if geom.geom_type == 'MultiPoint':
                                pontos_geom = geom.geoms
                            elif geom.geom_type == 'Point':
                                pontos_geom = [geom]
                            else:
                                continue
                            for pt in pontos_geom:
                                nx_coord, ny_coord = pt.x, pt.y
                                alt = pegar_elevacao(nx_coord, ny_coord)
                                if alt is not None:
                                    nasc_x.append(nx_coord); nasc_y.append(ny_coord); nasc_z.append(alt + 5)
                    except Exception as e:
                        print(f"Erro nas nascentes: {e}")

                return X, Y, z_reduzido, rios_x, rios_y, rios_z, nasc_x, nasc_y, nasc_z, None
        except Exception as e:
            return None, None, None, None, None, None, None, None, None, str(e)

    if not os.path.exists(CAMINHO_MDT):
        st.error(f"DTM file not found at: `{CAMINHO_MDT}`")
    else:
        X, Y, Z, rx, ry, rz, nx, ny, nz, erro_bacia = processar_modelo_e_vetores(CAMINHO_MDT, CAMINHO_RIOS, CAMINHO_NASCENTES)
        if erro_bacia:
            st.error(f"Error processing 3D watershed: `{erro_bacia}`")
        elif X is not None:
            fig_bacia = go.Figure()
            fig_bacia.add_trace(go.Surface(
                x=X, y=Y, z=Z, colorscale='Viridis', showscale=True,
                colorbar=dict(title=dict(text="Elevation (m)", font=dict(color="#38bdf8")), len=0.7, thickness=15, tickfont=dict(color="#f8fafc")),
                name="Terrain"
            ))
            if rx and len(rx) > 0:
                fig_bacia.add_trace(go.Scatter3d(x=rx, y=ry, z=rz, mode='lines', line=dict(color='#0ea5e9', width=4), name='Hydrography'))
            if nx and len(nx) > 0:
                fig_bacia.add_trace(go.Scatter3d(x=nx, y=ny, z=nz, mode='markers', marker=dict(size=4, color='#22d3ee', symbol='circle', line=dict(color='#ffffff', width=1)), name='Water Spring'))
            
            fig_bacia.update_layout(
                margin=dict(l=0, r=0, b=0, t=30), paper_bgcolor='#1e293b', font=dict(color='#f8fafc'),
                scene=dict(xaxis=dict(showgrid=False, zeroline=False, showbackground=False, visible=False),
                           yaxis=dict(showgrid=False, zeroline=False, showbackground=False, visible=False),
                           zaxis=dict(showgrid=True, gridcolor='#334155', zeroline=False, showbackground=False, title="Elevation (m)"),
                           aspectmode='manual', aspectratio=dict(x=1.2, y=1.2, z=0.25), 
                           camera=dict(eye=dict(x=1.0, y=-1.0, z=0.8), center=dict(x=0, y=0, z=-0.15))),
                height=550, showlegend=True, legend=dict(yanchor="top", y=0.95, xanchor="left", x=0.05, bgcolor="rgba(15, 23, 42, 0.8)")
            )
            col_3d, col_texto = st.columns([2.2, 1], gap="medium")
            with col_3d:
                st.plotly_chart(fig_bacia, use_container_width=True, key="grafico_mdt_3d")
            with col_texto:
                st.markdown('''
                <div style="height: 550px; overflow-y: auto; padding: 25px; border: 1px solid #334155; background-color: rgba(30, 41, 59, 0.5); border-radius: 8px; color: #e2e8f0; margin-top: 0px;">
                    <p style="text-align: justify; font-size: 0.92em; line-height: 1.6; margin-top: 0;">The extraction of hydrological features, such as drainage networks, basin boundaries, and springs, relies heavily on <b>Digital Terrain Models (DTMs)</b>.</p>
                    <p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">Datasets obtained from spaceborne missions, like the <b>Shuttle Radar Topography Mission (SRTM)</b>, provide the essential topographic framework. These active sensors emit microwave pulses to Earth and measure the backscattered signal's time-of-flight, generating global elevation grids.</p>
                    <p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">Using geoprocessing algorithms (such as the D8 flow direction method), we simulate how gravity dictates water movement across this digital landscape. The software calculates <b>flow accumulation</b> to identify pixels where runoff naturally concentrates, effectively carving out virtual streams and river networks.</p>
                    <p style="text-align: justify; font-size: 0.92em; line-height: 1.6;"><b>Springs</b> are modeled at the origin nodes of these high-accumulation pathways.</p>
                    <p style="text-align: justify; font-size: 0.92em; line-height: 1.6;">By overlaying these vector geometries onto a 3D topographic surface, we achieve a comprehensive spatial understanding critical for water resource management.</p>
                </div>
                ''', unsafe_allow_html=True)
        else:
            st.info("Unable to load data. Please check if the file paths are correct.")

@st.cache_data
def renderizar_pdf_certificado_html(caminho_pdf):
    if not os.path.exists(caminho_pdf):
        return None
    try:
        doc = fitz.open(caminho_pdf)
        imagens_html = ""
        for num_pagina in range(len(doc)):
            pagina = doc.load_page(num_pagina)
            pix = pagina.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
            img_b64 = base64.b64encode(pix.tobytes("jpeg", jpg_quality=85)).decode("utf-8")
            imagens_html += f'<img src="data:image/jpeg;base64,{img_b64}" style="width: 92%; height: auto; border-radius: 8px; box-shadow: 0 8px 25px rgba(0,0,0,0.5); margin-bottom: 16px; display: block;" />'
        doc.close()

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <script src="https://unpkg.com/@panzoom/panzoom@4.5.1/dist/panzoom.min.js"></script>
            <style>
                body, html {{ margin: 0; padding: 0; background-color: #0f172a; border-radius: 12px; overflow: hidden; font-family: sans-serif; }}
                #viewport {{ width: 100%; height: 540px; overflow-y: auto !important; overflow-x: hidden; box-sizing: border-box; }}
                #viewport::-webkit-scrollbar {{ width: 12px; }}
                #viewport::-webkit-scrollbar-track {{ background: #0f172a; border-radius: 0 12px 12px 0; }}
                #viewport::-webkit-scrollbar-thumb {{ background: #475569; border-radius: 6px; border: 2px solid #0f172a; }}
                #viewport::-webkit-scrollbar-thumb:hover {{ background: #38bdf8; }}
                #zoom-container {{ display: flex; flex-direction: column; align-items: center; padding: 18px 0; transform-origin: center top; }}
                .dica {{ position: fixed; bottom: 10px; left: 12px; background: rgba(30, 41, 59, 0.9); color: #94a3b8; padding: 5px 10px; border-radius: 6px; font-size: 11px; border: 1px solid #334155; pointer-events: none; z-index: 99; }}
                .btn-reset {{ position: fixed; bottom: 10px; right: 18px; background: #2563eb; color: white; border: none; padding: 5px 12px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer; z-index: 99; }}
                .btn-reset:hover {{ background: #3b82f6; }}
            </style>
        </head>
        <body>
            <div class="dica">💡 Scroll to browse pages | Ctrl + Scroll to Zoom | Drag to pan</div>
            <button class="btn-reset" id="reset-btn">Reset View</button>
            <div id="viewport"><div id="zoom-container">{imagens_html}</div></div>
            <script>
                const elem = document.getElementById('zoom-container');
                const viewport = document.getElementById('viewport');
                const panzoom = Panzoom(elem, {{ maxScale: 5, minScale: 0.6, step: 1.2, contain: false, canvas: false, overflow: 'auto' }});
                viewport.addEventListener('wheel', function(event) {{
                    if (event.ctrlKey) {{
                        event.preventDefault();
                        const fatorSensibilidade = Math.abs(event.deltaY) < 15 ? 1.5 : 0.7;
                        panzoom.zoomWithWheel(event, {{ step: fatorSensibilidade }});
                    }}
                }}, {{ passive: false }});
                document.getElementById('reset-btn').addEventListener('click', () => {{
                    panzoom.reset();
                    viewport.scrollTop = 0;
                }});
            </script>
        </body>
        </html>
        """
    except Exception:
        return None


if aba_ativa == "🏆 Certificates":
    st.markdown("### 🏆 Certificates")

    PASTA_CERTIFICADOS = "Data/Certificates"

    CERTIFICADOS = [
        {
            "titulo": "TOEFL iBT English Proficiency - C1 (100/120)",
            "instituicao": "Educational Testing Service (ETS)",
            "data": "19/12/2026",
            "local": "São Paulo, São Paulo, Brazil",
            "categoria": "Language Proficiency",
            "descricao": "Achieved an overall score of 100/120 (5.0/6.0), corresponding to CEFR Level C1 (Advanced English proficiency). Section scores: Listening 6.0/6.0, Writing 5.5/6.0, Speaking 4.5/6.0, and Reading 3.5/6.0.",
            "arquivo": f"{PASTA_CERTIFICADOS}/toefl.pdf"
        },
        {
            "titulo": "UAV-LiDAR Extension Project - Vassununga State Park",
            "instituicao": "Federal University of São Carlos (UFSCar - Proex)",
            "data": "15/12/2026",
            "local": "Araras, São Paulo, Brazil",
            "categoria": "Extension Project",
            "descricao": "Participated in the UFSCar extension project \"Digitizing the Giant Jequitibás of Vassununga State Park\" (Process 23112.021889/2025-63), coordinated by Prof. Dr. Ricardo Augusto Gorne Viani. Responsible for processing UAV-LiDAR data of \"The Patriarch\" <i>(Cariniana legalis)</i> to generate a Quantitative Structure Model (QSM) for volume and biomass estimation and a 3D mesh used to 3D-print a replica gifted to the park manager, as well as processing area-wide LiDAR data to estimate aboveground biomass across the conservation unit.",
            "arquivo": f"{PASTA_CERTIFICADOS}/Certificado_Jequitibas_Vassununga_assinado.pdf"
        },
        {
            "titulo": "Oral Presenter - 34th SIICUSP",
            "instituicao": "University of São Paulo (ESALQ/USP)",
            "data": "07/10/2026",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Oral Presentation",
            "descricao": "Delivered an oral presentation titled \"Quantitative Structure Modeling Using LiDAR of the Patriarch (Cariniana legalis) in Vassununga State Park\" at the 34th SIICUSP. The study used Aerial Laser Scanning (DJI Matrice 350 with a Zenmuse L2 sensor), CloudCompare, and the TreeQSM algorithm in MATLAB to generate a 3D structural model of the tree and estimate its volume (255.18 m³), aboveground biomass, and carbon stock.",
            "arquivo": f"{PASTA_CERTIFICADOS}/siicusp.pdf"
        },
        {
            "titulo": "Workshop Speaker - Latin American Regional Meeting (LARM / IFSA)",
            "instituicao": "International Forestry Students' Association (IFSA)",
            "data": "09/08/2026",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Workshop Speaker",
            "descricao": "Delivered a workshop in Spanish titled \"Discovering Brazil: Biomes, Territory, and the MapBiomas Network\" for forestry students at the IFSA Latin American Regional Meeting (LARM). Introduced Brazil's six terrestrial biomes alongside foundational remote sensing concepts, including satellite monitoring history, radiance, and spectral reflectance. Presented the MapBiomas Network's open-science methodology, combining satellite imagery and machine learning, and demonstrated its thematic platforms for monitoring land-use change, fire, deforestation alerts, surface water, and ecological recovery across Latin America. Concluded with an applied case study on landscape connectivity and ecological corridor modeling between protected areas in the Atlantic Forest.",
            "arquivo": f"{PASTA_CERTIFICADOS}/larm_ifsa_2026.pdf"
        },
        {
            "titulo": "Presenter - MapBiomas User Summit 2026",
            "instituicao": "Instituto de Apoio ao MapBiomas (INSPER)",
            "data": "08/07/2026 - 09/07/2026",
            "local": "São Paulo, São Paulo, Brazil",
            "categoria": "Conference",
            "descricao": "Attended the MapBiomas User Summit 2026, organized by the Instituto de Apoio ao MapBiomas at INSPER in São Paulo. Presented the research work entitled \"Integrating native vegetation deficits into the modeling of ecological corridors between Protected Areas in Brazil\" during the Landscape Ecology and Regional Scale Conservation session.",
            "arquivo": f"{PASTA_CERTIFICADOS}/mapbiomas_summit_2026.pdf"
        },
        {
            "titulo": "FAPESP Research Fellowships - Scientific Initiation and BEPE (UPM)",
            "instituicao": "São Paulo Research Foundation (FAPESP) | ESALQ/USP and UPM",
            "data": "01/03/2025 - 17/05/2026",
            "local": "Piracicaba, Brazil and Madrid, Spain",
            "categoria": "Research Fellowship",
            "descricao": "Awarded two exclusive-dedication FAPESP fellowships under the supervision of Prof. Dr. Matheus Pinheiro Ferreira (ESALQ/USP): (1) Scientific Initiation in Brazil (Process 2024/16062-0; Mar–Aug 2025 and Jan–May 2026) on integrating environmental compensations and native vegetation (LPVN) deficits into ecological corridor modeling between conservation units; and (2) Research Internship Abroad - BEPE/RIA (Process 2025/07024-0; Sep–Dec 2025) at Universidad Politécnica de Madrid, Spain, supervised by Prof. Dr. Santiago Saura Martínez de Toda, applying Conefor to model ecological corridors between conservation units in Brazil.",
            "arquivo": f"{PASTA_CERTIFICADOS}/certificado_fapesp.pdf"
        },
        {
            "titulo": "Landscape Ecology Modeling Workshop Speaker",
            "instituicao": "Luiz de Queiroz College of Agriculture (ESALQ/USP)",
            "data": "18/04/2026",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Workshop Speaker",
            "descricao": "Organized and instructed an intensive practical workshop on landscape ecology modeling for 40 undergraduate Forest Engineering students at ESALQ/USP. Guided participants through core theoretical concepts and spatial analysis workflows in a geographic information system, focusing on ecological corridor simulation and landscape connectivity assessment using specialized tools such as LSCorridors and Conefor.",
            "arquivo": f"{PASTA_CERTIFICADOS}/landscape_ecology_workshop_2026.pdf"
        },
        {
            "titulo": "RPAS / Drone Geotechnologies Applied to Forest Resources (20h)",
            "instituicao": "CePE-Geo / Rede Floresta",
            "data": "05/03/2026",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Technical Training",
            "descricao": "Completed a 20-hour training course on Remotely Piloted Aircraft Systems (RPAS) applied to forest resources, instructed by Dr. Paulo Guilherme Molin and coordinated by Dr. Pedro Henrique Santin Brancalion. Covered RPAS fundamentals, onboard sensors, applied legislation, mission planning, environmental monitoring applications, and practical flight planning and drone execution for geospatial data acquisition.",
            "arquivo": f"{PASTA_CERTIFICADOS}/Drone_Certificate.pdf"
        },
        {
            "titulo": "Geotechnologies Training: GNSS, Total Station and Leveling (15h)",
            "instituicao": "CePE-Geo / UFSCar (Lagoa do Sino)",
            "data": "25/02/2026",
            "local": "UFSCar Lagoa do Sino, São Paulo, Brazil",
            "categoria": "Technical Training",
            "descricao": "Completed a 15-hour theoretical and practical training course in geotechnologies offered by CePE-Geo at UFSCar/LS and taught by Dra. Melodie Kern Sarubo Dorth (coordinated by Dr. Paulo Guilherme Molin). Covered topographic surveys, GNSS positioning, total station operation, leveling, and georeferencing techniques.",
            "arquivo": f"{PASTA_CERTIFICADOS}/GNSS_Certificate.pdf"
        },
        {
            "titulo": "Poster Presenter - British Ecological Society Annual Meeting",
            "instituicao": "British Ecological Society (BES)",
            "data": "16/12/2025 - 19/12/2025",
            "local": "Edinburgh, Scotland",
            "categoria": "International Conference",
            "descricao": "Presented the research poster titled \"From Legal Restoration to Functional Corridors: Modeling Landscape Connectivity in São Paulo State, Brazil\" at the British Ecological Society Annual Meeting in Edinburgh, Scotland.",
            "arquivo": f"{PASTA_CERTIFICADOS}/bes.png"
        },
        {
            "titulo": "Environmental Compliance Group Coordinator (GADE)",
            "instituicao": "Luiz de Queiroz College of Agriculture (ESALQ/USP)",
            "data": "01/07/2021 - 31/10/2023",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Group Coordination",
            "descricao": "Acted as coordinator of the Environmental Compliance Group (GADE) at ESALQ/USP, leading team management, people development, and strategic decision-making. Conducted forest monitoring, management, and ecological restoration of protected areas across the campus, and enhanced practical skills through rural extension projects by successfully executing the ecological restoration of a protected area on a smallholder rural property.",
            "arquivo": f"{PASTA_CERTIFICADOS}/gade.pdf"
        },
        {
            "titulo": "Organizing Coordinator - 10th Workshop on Forest Restoration",
            "instituicao": "Luiz de Queiroz College of Agriculture (ESALQ/USP)",
            "data": "25/08/2023 - 27/08/2023",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Event Coordination",
            "descricao": "Coordinated the 10th Workshop on Forest Restoration (Special Edition: Forest and Water) at ESALQ/USP. Managed the event structure for over 250 researchers and professionals, coordinating thematic sessions on restoration ecology, large-scale projects, public policies, and the ecohydrological dynamics of watersheds.",
            "arquivo": f"{PASTA_CERTIFICADOS}/10th_workshop_restoration_2023.pdf"
        },
        {
            "titulo": "NewFor Project - Forest Inventory Field Training (64h)",
            "instituicao": "Tropical Silviculture Laboratory (LASTROP — ESALQ/USP)",
            "data": "01/03/2023 - 10/03/2023",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Field Training",
            "descricao": "Completed 64 hours of field training linked to the FAPESP thematic project \"NewFor\" at LASTROP (ESALQ/USP), coordinated by Prof. Dr. Pedro Brancalion. Activities covered forest inventory protocols, forest mensuration, collection and preparation of botanical material for taxonomic identification, chemical and structural soil sampling, and measurement of ecological attributes in forest plots.",
            "arquivo": f"{PASTA_CERTIFICADOS}/Certificado_NewFor.pdf"
        },
        {
            "titulo": "Organizing Committee - 9th Workshop on Forest Restoration",
            "instituicao": "Luiz de Queiroz College of Agriculture (ESALQ/USP)",
            "data": "23/09/2022 - 25/09/2022",
            "local": "Piracicaba, São Paulo, Brazil",
            "categoria": "Event Organization",
            "descricao": "Served on the organizing committee for the 9th Workshop on Forest Restoration. Supported the dissemination of scientific research and fostered discussions on applied forest ecology and restoration practices within the academic community.",
            "arquivo": f"{PASTA_CERTIFICADOS}/9th_workshop_restoration_2022.pdf"
        },
    ]

    col_lista, col_viewer = st.columns([1.15, 2], gap="large")

    with col_lista:
        titulos = [c["titulo"] for c in CERTIFICADOS]
        selecionado = st.radio(
            "Select a certificate to inspect:",
            titulos,
            key="radio_certificados"
        )
        cert_atual = next(c for c in CERTIFICADOS if c["titulo"] == selecionado)

        st.markdown(f"""
        <div style="background-color: #1e293b; border: 1px solid #334155; border-left: 4px solid #38bdf8; border-radius: 12px; padding: 18px; margin-top: 14px; max-height: 320px; overflow-y: auto;">
            <span style="background: rgba(56, 189, 248, 0.15); color: #38bdf8; font-size: 0.72rem; font-weight: 600; padding: 3px 10px; border-radius: 12px; text-transform: uppercase;">
                {cert_atual['categoria']}
            </span>
            <h4 style="margin: 10px 0 4px 0; color: #f8fafc;">{cert_atual['titulo']}</h4>
            <p style="margin: 0 0 4px 0; color: #93c5fd; font-size: 0.86rem; font-weight: 500;">{cert_atual['instituicao']}</p>
            <p style="margin: 0 0 12px 0; color: #94a3b8; font-size: 0.8rem;">📅 {cert_atual['data']} &nbsp;|&nbsp; 📍 {cert_atual['local']}</p>
            <p style="margin: 0; color: #cbd5e1; font-size: 0.88rem; line-height: 1.55; text-align: justify;">{cert_atual['descricao']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col_viewer:
        caminho = cert_atual["arquivo"]
        if os.path.exists(caminho):
            if caminho.lower().endswith(".pdf"):
                html_cert = renderizar_pdf_certificado_html(caminho)
                if html_cert:
                    components.html(html_cert, height=545, scrolling=False)
                else:
                    st.error("Error rendering the certificate PDF.")
            else:
                st.image(Image.open(caminho), use_container_width=True)
        else:
            st.warning(f"File not found at:\n`{caminho}`")
            st.image("https://placehold.co/900x600/1e293b/38bdf8?text=Certificate+Preview", use_container_width=True)

if aba_ativa == "🎬 Videos":
    st.markdown("### 🎬 Videos")

    VIDEOS = [
        {
            "aba": "The Patriarch (LiDAR and QSM)",
            "titulo": "Quantitative Structure Modeling (QSM) of the Patriarch",
            "local": "Vassununga State Park, São Paulo, Brazil",
            "equipamento": "DJI Matrice 350 + Zenmuse L2 (LiDAR)",
            "categoria": "LiDAR and 3D Modeling",
            "url": "https://www.youtube.com/watch?v=fUzVkJvRZ_E",
            "descricao": (
                "A 360° look at the UAV-LiDAR point cloud of \"The Patriarch\" (O Patriarca), "
                "an ancient Pink Jequitibá (Cariniana legalis) standing 43.44 m tall with a DBH of 3.33 m. "
                "The video walks through the complete processing workflow: leaf-wood separation, "
                "Quantitative Structure Modeling (TreeQSM) estimating a total volume of 255.18 m³, "
                "and 3D mesh generation for 3D printing."
            )
        },
        {
            "aba": "Da Serra Ambiental Nursery",
            "titulo": "Daily Operations at Da Serra Ambiental Nursery",
            "local": "Joanópolis, São Paulo State, Brazil",
            "equipamento": "DJI Mini 2",
            "categoria": "Drone and Restoration",
            "url": "https://www.youtube.com/watch?v=_dn9rUzJy6s",
            "descricao": (
                "Behind the scenes of the daily operations at Da Serra Ambiental, a native tree nursery "
                "dedicated to ecological restoration and forest conservation. Combines ground shots and "
                "aerial drone footage capturing the workflow and scale of native seedling production."
            )
        },
        # Para adicionar mais sub-abas de vídeo no futuro, basta copiar um bloco acima e colar aqui
    ]

    sub_abas = st.tabs([v["aba"] for v in VIDEOS])

    for sub_aba, video in zip(sub_abas, VIDEOS):
        with sub_aba:
            st.markdown("<br>", unsafe_allow_html=True)
            col_video, col_info = st.columns([2, 1.1], gap="large")

            with col_video:
                st.video(video["url"])

            with col_info:
                st.markdown(f"""
                <div style="background-color: #1e293b; border: 1px solid #334155; border-left: 4px solid #38bdf8; border-radius: 12px; padding: 20px;">
                    <span style="background: rgba(56, 189, 248, 0.15); color: #38bdf8; font-size: 0.72rem; font-weight: 600; padding: 3px 10px; border-radius: 12px; text-transform: uppercase;">
                        {video['categoria']}
                    </span>
                    <h4 style="margin: 12px 0 6px 0; color: #f8fafc;">{video['titulo']}</h4>
                    <p style="margin: 0 0 12px 0; color: #94a3b8; font-size: 0.82rem;">
                        📍 {video['local']} &nbsp;|&nbsp; 🚁 {video['equipamento']}
                    </p>
                    <p style="margin: 0; color: #cbd5e1; font-size: 0.9rem; line-height: 1.6; text-align: justify;">
                        {video['descricao']}
                    </p>
                </div>
                """, unsafe_allow_html=True)

if aba_ativa == "📸 Photos":
    st.markdown("### 📸 Fieldwork and Photo Gallery")

    PASTA_PHOTOS = "Data/Photos"
    EXTENSOES_VALIDAS = (".jpg", ".jpeg", ".png", ".webp")
    NUM_COLUNAS = 4

    if not os.path.exists(PASTA_PHOTOS):
        st.warning(f"Folder not found: `{PASTA_PHOTOS}`")
    else:
        diretorios = sorted([
            d for d in os.listdir(PASTA_PHOTOS)
            if os.path.isdir(os.path.join(PASTA_PHOTOS, d))
        ])

        fotos_raiz = sorted([
            os.path.join(PASTA_PHOTOS, f)
            for f in os.listdir(PASTA_PHOTOS)
            if os.path.isfile(os.path.join(PASTA_PHOTOS, f)) and f.lower().endswith(EXTENSOES_VALIDAS)
        ])

        mapa_albuns = {}

        if fotos_raiz:
            mapa_albuns[f"📷 General Gallery ({len(fotos_raiz)} photos)"] = fotos_raiz

        for d in diretorios:
            caminho_dir = os.path.join(PASTA_PHOTOS, d)
            fotos_dir = sorted([
                os.path.join(caminho_dir, f)
                for f in os.listdir(caminho_dir)
                if f.lower().endswith(EXTENSOES_VALIDAS)
            ])
            nome_exibicao = f"📁 {d.replace('_', ' ')} ({len(fotos_dir)} photos)"
            mapa_albuns[nome_exibicao] = fotos_dir

        if not mapa_albuns:
            st.info("No photos or albums found inside `Data/Photos`.")
        else:
            if len(mapa_albuns) > 1:
                album_escolhido = st.selectbox(
                    "Select an album:",
                    list(mapa_albuns.keys()),
                    key="select_album_photos"
                )
            else:
                album_escolhido = list(mapa_albuns.keys())[0]

            fotos = mapa_albuns[album_escolhido]

            if not fotos:
                st.info("This album has no images yet.")
            else:
                cols = st.columns(NUM_COLUNAS, gap="medium")
                for idx, caminho_foto in enumerate(fotos):
                    with cols[idx % NUM_COLUNAS]:
                        st.image(caminho_foto, use_container_width=True)

st.markdown("---")
st.markdown("<div style='text-align: center; color: #94a3b8;'>© 2026 Eduardo - Built with Streamlit</div>", unsafe_allow_html=True)