import streamlit as st
import hashlib
import hmac
import json
import os
import re
from datetime import datetime

# ── Configuracao da pagina ───────────────────────────────────────────────────
st.set_page_config(
    page_title="Protocolo Aletheia – Souza Construtora",
    page_icon="🔐",
    layout="centered",
)

# ── Caminhos de dados ────────────────────────────────────────────────────────
COFRE_PATH    = "cofre.json"
USUARIOS_PATH = "usuarios.json"

# ════════════════════════════════════════════════════════════════════════════
# UTILITARIOS GERAIS
# ════════════════════════════════════════════════════════════════════════════

def _hash(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()

def email_valido(email: str) -> bool:
    return bool(re.match(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$", email.strip()))

# ── Cofre ────────────────────────────────────────────────────────────────────
def carregar_cofre() -> dict:
    if os.path.exists(COFRE_PATH):
        with open(COFRE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def salvar_cofre(cofre: dict):
    with open(COFRE_PATH, "w", encoding="utf-8") as f:
        json.dump(cofre, f, ensure_ascii=False, indent=2)

def gerar_hash_arquivo(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()

# ── Usuarios ─────────────────────────────────────────────────────────────────
def carregar_usuarios() -> dict:
    """Retorna dict  {email: {nome, hash_senha, perfil, criado_em}}"""
    if os.path.exists(USUARIOS_PATH):
        with open(USUARIOS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    # Cria admin padrao na primeira execucao
    admin = {
        "admin@souzaconstrutora.com": {
            "nome":       "Administrador",
            "hash_senha": _hash("Aletheia@2025!"),
            "perfil":     "admin",
            "criado_em":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    }
    salvar_usuarios(admin)
    return admin

def salvar_usuarios(usuarios: dict):
    with open(USUARIOS_PATH, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, ensure_ascii=False, indent=2)

def verificar_login(email: str, senha: str) -> bool:
    usuarios = carregar_usuarios()
    dados = usuarios.get(email.strip().lower())
    if dados is None:
        hmac.compare_digest(_hash("dummy"), _hash("x"))
        return False
    return hmac.compare_digest(_hash(senha), dados["hash_senha"])

def cadastrar_usuario(nome: str, email: str, senha: str, perfil: str = "auditor") -> tuple[bool, str]:
    if not nome.strip():
        return False, "Informe o nome completo."
    if not email_valido(email):
        return False, "E-mail invalido."
    if len(senha) < 8:
        return False, "A senha deve ter pelo menos 8 caracteres."
    usuarios = carregar_usuarios()
    chave = email.strip().lower()
    if chave in usuarios:
        return False, "Este e-mail ja esta cadastrado."
    usuarios[chave] = {
        "nome":       nome.strip(),
        "hash_senha": _hash(senha),
        "perfil":     perfil,
        "criado_em":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    salvar_usuarios(usuarios)
    return True, "Usuario cadastrado com sucesso."

# ════════════════════════════════════════════════════════════════════════════
# CSS BASE (login + portal)
# ════════════════════════════════════════════════════════════════════════════
CSS_BASE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500&display=swap');
html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
.stApp { background-color: #0d0f14; color: #e8e6e1; }
header { visibility: hidden !important; }
[data-testid="stSidebar"] { display: none !important; }

/* ── Login / Cadastro ── */
.auth-wrap {
    max-width: 440px;
    margin: 3rem auto 0;
    padding: 2.8rem 2.4rem 2.2rem;
    background: #13161f;
    border: 1px solid #1f2433;
    border-radius: 10px;
    box-shadow: 0 8px 40px #00000099;
}
.auth-logo { text-align: center; margin-bottom: 1.8rem; }
.auth-logo .company {
    font-size: 0.7rem; letter-spacing: 0.35em;
    color: #c8a96e; text-transform: uppercase; margin-bottom: 0.35rem;
}
.auth-logo h2 {
    font-family: 'Playfair Display', serif;
    font-size: 1.85rem; color: #f5f0e8; margin: 0;
}
.auth-logo .divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #c8a96e 40%, #c8a96e 60%, transparent);
    margin: 0.45rem auto; width: 55%;
}
.auth-logo .sub {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.6rem; color: #3a3f52;
    letter-spacing: 0.18em; text-transform: uppercase;
}
.auth-footer {
    text-align: center; margin-top: 1.2rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.6rem; color: #2e3244; letter-spacing: 0.12em;
}
.tab-link {
    text-align: center; margin-top: 1rem;
    font-family: 'IBM Plex Sans', sans-serif; font-size: 0.8rem; color: #556;
}
.tab-link a { color: #c8a96e; text-decoration: none; cursor: pointer; }

/* ── Portal ── */
.aletheia-header {
    text-align: center; padding: 2.2rem 0 1.4rem;
    border-bottom: 1px solid #2a2f3e; margin-bottom: 2rem;
}
.aletheia-header .company {
    font-weight: 300; font-size: 0.75rem; letter-spacing: 0.35em;
    color: #c8a96e; text-transform: uppercase; margin-bottom: 0.35rem;
}
.aletheia-header h1 {
    font-family: 'Playfair Display', serif; font-size: 2.3rem;
    color: #f5f0e8; letter-spacing: 0.05em; margin: 0; line-height: 1.2;
}
.aletheia-header .subtitle {
    font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
    color: #3a3f52; letter-spacing: 0.2em; margin-top: 0.55rem; text-transform: uppercase;
}
.gold-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #c8a96e 40%, #c8a96e 60%, transparent);
    margin: 0.4rem auto 0; width: 60%;
}
.session-bar {
    display: flex; justify-content: flex-end; align-items: center;
    gap: 1rem; padding: 0.4rem 0 0.8rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem; color: #3a3f52; letter-spacing: 0.1em;
}
.session-bar .user-pill {
    background: #1a1d2a; border: 1px solid #2a2f3e;
    color: #c8a96e; padding: 0.2rem 0.8rem;
    border-radius: 20px; font-size: 0.7rem;
}
.card {
    background: #13161f; border: 1px solid #1f2433;
    border-radius: 8px; padding: 1.8rem 2rem; margin-bottom: 1.2rem;
}
.hash-box {
    background: #080a10; border: 1px solid #c8a96e44;
    border-radius: 6px; padding: 1rem 1.2rem;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem;
    color: #c8a96e; word-break: break-all; line-height: 1.6; margin: 0.8rem 0;
}
.badge-ok {
    display: inline-block; background: #0d2b1f; border: 1px solid #2ecc71;
    color: #2ecc71; font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem; padding: 0.35rem 1rem; border-radius: 4px;
    letter-spacing: 0.12em; font-weight: 600;
}
.badge-fail {
    display: inline-block; background: #2b0d0d; border: 1px solid #e74c3c;
    color: #e74c3c; font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem; padding: 0.35rem 1rem; border-radius: 4px;
    letter-spacing: 0.12em; font-weight: 600;
}
.cofre-table {
    width: 100%; border-collapse: collapse;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; margin-top: 1rem;
}
.cofre-table th {
    background: #1a1d2a; color: #c8a96e; padding: 0.6rem 0.8rem;
    text-align: left; letter-spacing: 0.1em; border-bottom: 1px solid #2a2f3e;
}
.cofre-table td {
    padding: 0.55rem 0.8rem; border-bottom: 1px solid #1a1d2a;
    color: #9a9ea8; vertical-align: top;
}
.cofre-table tr:hover td { background: #161924; color: #e8e6e1; }
.hash-cell {
    max-width: 160px; overflow: hidden;
    text-overflow: ellipsis; white-space: nowrap; color: #c8a96e99;
}
.footer {
    text-align: center; color: #2e3244;
    font-family: 'IBM Plex Mono', monospace; font-size: 0.63rem;
    letter-spacing: 0.15em; padding: 2rem 0 1rem;
    border-top: 1px solid #1a1d2a; margin-top: 2.5rem;
}
/* Streamlit overrides */
.stButton > button {
    background: #c8a96e !important; color: #080a10 !important;
    border: none !important; font-family: 'IBM Plex Sans', sans-serif !important;
    font-weight: 600 !important; letter-spacing: 0.08em !important;
    border-radius: 4px !important; padding: 0.5rem 1.5rem !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
.stTextInput > div > div > input {
    background: #080a10 !important; border: 1px solid #2a2f3e !important;
    color: #e8e6e1 !important; font-family: 'IBM Plex Sans', sans-serif !important;
    border-radius: 4px !important;
}
.stTextInput > div > div > input:focus {
    border-color: #c8a96e !important; box-shadow: 0 0 0 1px #c8a96e44 !important;
}
.stSelectbox > div > div {
    background: #080a10 !important; border-color: #2a2f3e !important;
    color: #e8e6e1 !important;
}
.stFileUploader > div, div[data-testid="stFileUploadDropzone"] {
    background: #080a10 !important; border: 1px dashed #2a2f3e !important;
    border-radius: 6px !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: #0d0f14; border-bottom: 1px solid #2a2f3e; gap: 0;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important; color: #556 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.85rem !important; letter-spacing: 0.06em !important;
    padding: 0.7rem 1.8rem !important; border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #c8a96e !important; border-bottom: 2px solid #c8a96e !important;
}
.logout-btn > button {
    background: transparent !important; color: #556 !important;
    border: 1px solid #2a2f3e !important; font-size: 0.72rem !important;
    padding: 0.25rem 0.9rem !important;
}
.logout-btn > button:hover {
    border-color: #c8a96e !important; color: #c8a96e !important; opacity: 1 !important;
}
</style>
"""

# ════════════════════════════════════════════════════════════════════════════
# TELA DE AUTENTICACAO  (Login + Cadastro em abas)
# ════════════════════════════════════════════════════════════════════════════
def tela_autenticacao():
    st.markdown(CSS_BASE, unsafe_allow_html=True)

    st.markdown("""
    <div class="auth-wrap">
        <div class="auth-logo">
            <div class="company">Souza Construtora</div>
            <h2>Protocolo Aletheia</h2>
            <div class="divider"></div>
            <div class="sub">Acesso Restrito &nbsp;·&nbsp; Autenticacao Obrigatoria</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 2.2, 1])
    with col_c:
        modo = st.radio(
            "modo",
            ["Entrar", "Cadastrar"],
            horizontal=True,
            label_visibility="collapsed",
        )

        st.markdown("<div style='margin-top:0.6rem;'></div>", unsafe_allow_html=True)

        # ── LOGIN ────────────────────────────────────────────────────────────
        if modo == "Entrar":
            email = st.text_input("E-mail", placeholder="voce@empresa.com", key="l_email")
            senha = st.text_input("Senha",  placeholder="••••••••••••", type="password", key="l_senha")

            if st.button("Entrar", use_container_width=True, key="btn_entrar"):
                e = email.strip().lower()
                if not e or not senha:
                    st.error("Preencha e-mail e senha.")
                elif verificar_login(e, senha):
                    usuarios = carregar_usuarios()
                    dados    = usuarios[e]
                    st.session_state["autenticado"]    = True
                    st.session_state["usuario_email"]  = e
                    st.session_state["usuario_nome"]   = dados["nome"]
                    st.session_state["usuario_perfil"] = dados["perfil"]
                    st.rerun()
                else:
                    st.error("E-mail ou senha incorretos.")

            st.markdown("""
            <div class="auth-footer">
                ACESSO MONITORADO &nbsp;·&nbsp; USO EXCLUSIVO AUTORIZADO
            </div>""", unsafe_allow_html=True)

        # ── CADASTRO ─────────────────────────────────────────────────────────
        else:
            st.markdown(
                "<p style='color:#556;font-size:0.8rem;margin:0 0 0.8rem;'>"
                "Preencha os dados para solicitar acesso ao portal.</p>",
                unsafe_allow_html=True,
            )
            nome_novo  = st.text_input("Nome completo",  placeholder="Joao da Silva",        key="c_nome")
            email_novo = st.text_input("E-mail",         placeholder="joao@souzaconstrutora.com", key="c_email")
            senha_nova = st.text_input("Senha",          placeholder="Minimo 8 caracteres",  type="password", key="c_senha")
            conf_senha = st.text_input("Confirmar senha",placeholder="Repita a senha",       type="password", key="c_conf")

            perfis_disp = ["auditor", "admin"]
            perfil_novo = st.selectbox("Perfil de acesso", perfis_disp, key="c_perfil")

            st.markdown(
                "<p style='color:#3a3f52;font-size:0.72rem;margin:0.4rem 0 0;font-family:IBM Plex Mono,monospace;'>"
                "auditor — apenas verifica &nbsp;|&nbsp; admin — cadastra e gerencia</p>",
                unsafe_allow_html=True,
            )

            if st.button("Criar conta", use_container_width=True, key="btn_cadastrar"):
                if senha_nova != conf_senha:
                    st.error("As senhas nao coincidem.")
                else:
                    ok, msg = cadastrar_usuario(nome_novo, email_novo, senha_nova, perfil_novo)
                    if ok:
                        st.success(f"{msg} Faca login para continuar.")
                    else:
                        st.error(msg)


# ── Estado inicial ───────────────────────────────────────────────────────────
if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

# ════════════════════════════════════════════════════════════════════════════
# GUARDA DE ACESSO
# ════════════════════════════════════════════════════════════════════════════
if not st.session_state["autenticado"]:
    tela_autenticacao()
    st.stop()

# ════════════════════════════════════════════════════════════════════════════
# PORTAL — so chega aqui quem esta autenticado
# ════════════════════════════════════════════════════════════════════════════
st.markdown(CSS_BASE, unsafe_allow_html=True)

usuario_nome   = st.session_state.get("usuario_nome",   "—")
usuario_email  = st.session_state.get("usuario_email",  "—")
usuario_perfil = st.session_state.get("usuario_perfil", "auditor")
is_admin       = usuario_perfil == "admin"

# ── Barra de sessao ──────────────────────────────────────────────────────────
col_info, col_btn = st.columns([6, 1])
with col_info:
    st.markdown(
        f'<div class="session-bar">'
        f'<span class="user-pill">&#9679; {usuario_nome}</span>'
        f'<span style="color:#2e3244">{usuario_email} &nbsp;·&nbsp; {usuario_perfil}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
with col_btn:
    st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
    if st.button("Sair", key="logout"):
        st.session_state.clear()
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ── Cabecalho ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="aletheia-header">
    <div class="company">Souza Construtora</div>
    <h1>Protocolo Aletheia</h1>
    <div class="gold-divider"></div>
    <div class="subtitle">Sistema de Autenticidade Documental &nbsp;·&nbsp; SHA-256</div>
</div>
""", unsafe_allow_html=True)

# ── Abas (admin ve aba extra de Usuarios) ────────────────────────────────────
if is_admin:
    aba_registrar, aba_auditoria, aba_cofre, aba_usuarios = st.tabs([
        "🔏  Registrar Documento",
        "🔍  Auditoria",
        "📦  Cofre",
        "👤  Usuarios",
    ])
else:
    aba_registrar, aba_auditoria, aba_cofre = st.tabs([
        "🔏  Registrar Documento",
        "🔍  Auditoria",
        "📦  Cofre",
    ])
    aba_usuarios = None

# ════════════════════════════════════════════════════════════════════════════
# ABA 1 — REGISTRAR DOCUMENTO
# ════════════════════════════════════════════════════════════════════════════
with aba_registrar:
    st.markdown("### Registrar novo documento")
    st.markdown(
        "<p style='color:#556;font-size:0.85rem;'>Faca upload do arquivo original. "
        "O hash SHA-256 sera gerado e armazenado no cofre como prova de integridade.</p>",
        unsafe_allow_html=True,
    )
    arquivo  = st.file_uploader("Selecione o arquivo", key="up_reg", label_visibility="collapsed")
    nome_doc = st.text_input("Identificador do documento", placeholder="Contrato-Obra-001")

    if st.button("Gerar Hash e Registrar", use_container_width=True):
        if not arquivo:
            st.warning("Nenhum arquivo selecionado.")
        elif not nome_doc.strip():
            st.warning("Informe um identificador para o documento.")
        else:
            conteudo    = arquivo.read()
            hash_gerado = gerar_hash_arquivo(conteudo)
            cofre       = carregar_cofre()
            if nome_doc in cofre:
                st.error(f"O identificador **{nome_doc}** ja existe no cofre.")
            else:
                cofre[nome_doc] = {
                    "arquivo_original": arquivo.name,
                    "hash_sha256":      hash_gerado,
                    "registrado_em":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "registrado_por":   f"{usuario_nome} <{usuario_email}>",
                    "tamanho_bytes":    len(conteudo),
                }
                salvar_cofre(cofre)
                st.success("Documento registrado com sucesso!")
                st.markdown(f"""
<div class="card">
    <p style="color:#c8a96e;font-family:'IBM Plex Sans';font-size:0.8rem;
              letter-spacing:0.12em;margin:0 0 0.5rem;text-transform:uppercase;">
        Hash SHA-256 gerado
    </p>
    <div class="hash-box">{hash_gerado}</div>
    <p style="color:#556;font-family:'IBM Plex Mono';font-size:0.7rem;margin:0.4rem 0 0;">
        {arquivo.name} &nbsp;·&nbsp; {len(conteudo):,} bytes &nbsp;·&nbsp;
        {datetime.now().strftime("%d/%m/%Y %H:%M")} &nbsp;·&nbsp; {usuario_nome}
    </p>
</div>""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# ABA 2 — AUDITORIA
# ════════════════════════════════════════════════════════════════════════════
with aba_auditoria:
    st.markdown("### Verificar autenticidade")
    st.markdown(
        "<p style='color:#556;font-size:0.85rem;'>Faca upload do arquivo a auditar e "
        "selecione o registro correspondente no cofre.</p>",
        unsafe_allow_html=True,
    )
    cofre_atual = carregar_cofre()
    if not cofre_atual:
        st.info("O cofre esta vazio. Registre documentos primeiro.")
    else:
        arq_aud = st.file_uploader("Arquivo a auditar", key="up_aud", label_visibility="collapsed")
        doc_sel = st.selectbox("Registro no cofre", options=list(cofre_atual.keys()))

        if st.button("Verificar Integridade", use_container_width=True):
            if not arq_aud:
                st.warning("Nenhum arquivo selecionado.")
            else:
                cont_aud   = arq_aud.read()
                hash_atual = gerar_hash_arquivo(cont_aud)
                hash_cofre = cofre_atual[doc_sel]["hash_sha256"]
                autentico  = hmac.compare_digest(hash_atual, hash_cofre)
                reg        = cofre_atual[doc_sel]

                if autentico:
                    st.markdown("""
<div style="background:#0d2b1f;border:1px solid #2ecc71;border-radius:8px;padding:1.5rem 2rem;margin:1rem 0;">
    <span class="badge-ok">&#10004; DOCUMENTO AUTENTICO</span>
    <p style="color:#2ecc71;font-family:'IBM Plex Sans';font-size:0.95rem;margin:0.8rem 0 0.3rem;font-weight:500;">
        Integridade confirmada &mdash; nenhuma alteracao detectada.
    </p>
    <p style="color:#1a7a46;font-family:'IBM Plex Mono';font-size:0.72rem;margin:0;">
        Os hashes SHA-256 sao identicos.
    </p>
</div>""", unsafe_allow_html=True)
                else:
                    st.markdown("""
<div style="background:#2b0d0d;border:1px solid #e74c3c;border-radius:8px;padding:1.5rem 2rem;margin:1rem 0;">
    <span class="badge-fail">&#10008; DOCUMENTO ADULTERADO</span>
    <p style="color:#e74c3c;font-family:'IBM Plex Sans';font-size:0.95rem;margin:0.8rem 0 0.3rem;font-weight:500;">
        Adulteracao detectada &mdash; arquivo modificado apos o registro.
    </p>
    <p style="color:#7a1a1a;font-family:'IBM Plex Mono';font-size:0.72rem;margin:0;">
        Os hashes SHA-256 sao diferentes.
    </p>
</div>""", unsafe_allow_html=True)

                cor = "#2ecc71" if autentico else "#e74c3c"
                st.markdown(f"""
<div class="card" style="margin-top:1rem;">
    <p style="color:#c8a96e;font-family:'IBM Plex Sans';font-size:0.75rem;
              letter-spacing:0.12em;text-transform:uppercase;margin:0 0 1rem;">
        Detalhes da comparacao
    </p>
    <table style="width:100%;font-family:'IBM Plex Mono';font-size:0.72rem;border-collapse:collapse;">
        <tr><td style="color:#556;padding:0.3rem 0;width:150px;">Documento</td>
            <td style="color:#e8e6e1;">{doc_sel}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Arquivo original</td>
            <td style="color:#9a9ea8;">{reg['arquivo_original']}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Hash no cofre</td>
            <td style="color:#c8a96e88;word-break:break-all;">{hash_cofre}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Hash auditado</td>
            <td style="color:{cor};word-break:break-all;">{hash_atual}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Registrado em</td>
            <td style="color:#9a9ea8;">{reg['registrado_em']}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Registrado por</td>
            <td style="color:#9a9ea8;">{reg.get('registrado_por','—')}</td></tr>
        <tr><td style="color:#556;padding:0.3rem 0;">Verificado por</td>
            <td style="color:#9a9ea8;">{usuario_nome} &lt;{usuario_email}&gt; &nbsp;·&nbsp;
            {datetime.now().strftime("%d/%m/%Y %H:%M")}</td></tr>
    </table>
</div>""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# ABA 3 — COFRE
# ════════════════════════════════════════════════════════════════════════════
with aba_cofre:
    st.markdown("### Documentos registrados")
    cofre_view = carregar_cofre()
    if not cofre_view:
        st.info("O cofre esta vazio.")
    else:
        st.markdown(
            f"<p style='color:#556;font-size:0.82rem;'>"
            f"Total: <strong style='color:#c8a96e;'>{len(cofre_view)}</strong> documento(s).</p>",
            unsafe_allow_html=True,
        )
        rows = ""
        for nome, d in cofre_view.items():
            h = d["hash_sha256"]
            rows += f"""
            <tr>
                <td style="color:#e8e6e1;">{nome}</td>
                <td>{d['arquivo_original']}</td>
                <td class="hash-cell" title="{h}">{h[:16]}…</td>
                <td>{d['registrado_em']}</td>
                <td>{d.get('registrado_por','—')}</td>
                <td style="text-align:right;">{d['tamanho_bytes']:,}</td>
            </tr>"""

        st.markdown(f"""
<div class="card">
<table class="cofre-table">
    <thead><tr>
        <th>Identificador</th><th>Arquivo</th><th>Hash</th>
        <th>Data</th><th>Por</th><th style="text-align:right;">Bytes</th>
    </tr></thead>
    <tbody>{rows}</tbody>
</table>
</div>""", unsafe_allow_html=True)

        with st.expander("Exportar cofre (JSON)"):
            st.download_button(
                "Baixar cofre.json",
                data=json.dumps(cofre_view, ensure_ascii=False, indent=2),
                file_name="cofre_aletheia.json",
                mime="application/json",
                use_container_width=True,
            )

        if is_admin:
            with st.expander("Remover registro"):
                doc_rm = st.selectbox("Registro a remover", list(cofre_view.keys()), key="rm_sel")
                if st.button("Remover", use_container_width=True):
                    cofre_view.pop(doc_rm, None)
                    salvar_cofre(cofre_view)
                    st.success(f"Registro **{doc_rm}** removido.")
                    st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# ABA 4 — USUARIOS  (somente admin)
# ════════════════════════════════════════════════════════════════════════════
if is_admin and aba_usuarios is not None:
    with aba_usuarios:
        st.markdown("### Gerenciar usuarios")

        usuarios_db = carregar_usuarios()

        # ── Tabela de usuarios ────────────────────────────────────────────
        st.markdown(
            f"<p style='color:#556;font-size:0.82rem;'>"
            f"Total: <strong style='color:#c8a96e;'>{len(usuarios_db)}</strong> usuario(s) cadastrado(s).</p>",
            unsafe_allow_html=True,
        )
        rows_u = ""
        for em, d in usuarios_db.items():
            badge_cor = "#c8a96e" if d["perfil"] == "admin" else "#556"
            rows_u += f"""
            <tr>
                <td style="color:#e8e6e1;">{d['nome']}</td>
                <td style="color:#9a9ea8;">{em}</td>
                <td><span style="color:{badge_cor};font-weight:600;">{d['perfil']}</span></td>
                <td style="color:#556;">{d['criado_em']}</td>
            </tr>"""

        st.markdown(f"""
<div class="card">
<table class="cofre-table">
    <thead><tr>
        <th>Nome</th><th>E-mail</th><th>Perfil</th><th>Criado em</th>
    </tr></thead>
    <tbody>{rows_u}</tbody>
</table>
</div>""", unsafe_allow_html=True)

        # ── Adicionar novo usuario ────────────────────────────────────────
        with st.expander("Adicionar novo usuario"):
            n_nome  = st.text_input("Nome completo",   key="a_nome")
            n_email = st.text_input("E-mail",          key="a_email")
            n_senha = st.text_input("Senha inicial",   type="password", key="a_senha")
            n_perf  = st.selectbox("Perfil", ["auditor", "admin"], key="a_perf")
            if st.button("Cadastrar usuario", use_container_width=True, key="btn_add"):
                ok, msg = cadastrar_usuario(n_nome, n_email, n_senha, n_perf)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        # ── Remover usuario ───────────────────────────────────────────────
        with st.expander("Remover usuario"):
            emails_disp = [e for e in usuarios_db if e != usuario_email]
            if not emails_disp:
                st.info("Nenhum outro usuario para remover.")
            else:
                rm_email = st.selectbox("Selecione o usuario", emails_disp, key="rm_user")
                st.markdown(
                    f"<p style='color:#556;font-size:0.8rem;'>Nome: "
                    f"<strong style='color:#e8e6e1;'>{usuarios_db[rm_email]['nome']}</strong></p>",
                    unsafe_allow_html=True,
                )
                if st.button("Remover usuario", use_container_width=True, key="btn_rm_user"):
                    usuarios_db.pop(rm_email, None)
                    salvar_usuarios(usuarios_db)
                    st.success(f"Usuario {rm_email} removido.")
                    st.rerun()

        # ── Exportar usuarios ─────────────────────────────────────────────
        with st.expander("Exportar lista de usuarios (JSON)"):
            exportar = {
                e: {k: v for k, v in d.items() if k != "hash_senha"}
                for e, d in usuarios_db.items()
            }
            st.download_button(
                "Baixar usuarios.json",
                data=json.dumps(exportar, ensure_ascii=False, indent=2),
                file_name="usuarios_aletheia.json",
                mime="application/json",
                use_container_width=True,
            )

# ── Rodape ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    SOUZA CONSTRUTORA &nbsp;·&nbsp; PROTOCOLO ALETHEIA &nbsp;·&nbsp;
    SHA-256 DOCUMENT INTEGRITY SYSTEM
</div>
""", unsafe_allow_html=True)
