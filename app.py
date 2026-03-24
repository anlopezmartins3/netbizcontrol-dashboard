
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
import random
import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = Path(__file__).parent / "netbizcontrol.db"

st.set_page_config(
    page_title="NetBizControl Command Center",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

THEME_CSS = """
<style>
:root {
  --bg: #07111f;
  --bg-soft: #0c1729;
  --bg-deep: #050c18;
  --surface: rgba(17, 26, 48, 0.78);
  --surface-2: rgba(14, 23, 43, 0.78);
  --surface-3: rgba(24, 36, 63, 0.72);
  --surface-light: rgba(255, 255, 255, 0.04);
  --navy: #2563eb;
  --navy-soft: #60a5fa;
  --gold: #facc15;
  --gold-strong: #fbbf24;
  --white: #ffffff;
  --text: rgba(255, 255, 255, 0.96);
  --text-soft: rgba(255, 255, 255, 0.78);
  --text-muted: rgba(255, 255, 255, 0.56);
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.16);
  --shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
  --glow-blue: 0 0 0 1px rgba(96, 165, 250, 0.14), 0 16px 48px rgba(37, 99, 235, 0.18);
  --glow-gold: 0 0 0 1px rgba(250, 204, 21, 0.1), 0 16px 48px rgba(250, 204, 21, 0.12);
  --radius: 22px;
  --radius-lg: 30px;
  --radius-xl: 36px;
}
html, body, [data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 12% 8%, rgba(37, 99, 235, 0.18), transparent 28%),
    radial-gradient(circle at 85% 18%, rgba(250, 204, 21, 0.09), transparent 20%),
    radial-gradient(circle at 50% 100%, rgba(37, 99, 235, 0.10), transparent 30%),
    linear-gradient(180deg, #06101d 0%, #091321 42%, #06101a 100%) !important;
  color: var(--text) !important;
}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(10, 18, 34, 0.92) 0%, rgba(8, 15, 28, 0.96) 100%);
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * {
  color: var(--text) !important;
}
.block-container {
  padding-top: 2rem;
  padding-bottom: 2rem;
}
.main-title {
  font-size: 3rem;
  line-height: 0.95;
  font-weight: 900;
  letter-spacing: -0.06em;
  margin-bottom: 0.5rem;
}
.main-title .gold {
  color: var(--gold);
}
.subtitle {
  color: var(--text-soft);
  font-size: 1.05rem;
  line-height: 1.7;
  margin-bottom: 1.5rem;
  max-width: 900px;
}
.glass-card {
  background: linear-gradient(180deg, rgba(17, 26, 48, 0.78) 0%, rgba(10, 17, 31, 0.84) 100%);
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
  border-radius: 24px;
  padding: 1.1rem 1.2rem;
  backdrop-filter: blur(18px);
}
.metric-card {
  background: linear-gradient(180deg, rgba(18, 28, 48, 0.84) 0%, rgba(10, 18, 34, 0.82) 100%);
  border: 1px solid var(--border);
  box-shadow: var(--glow-blue);
  border-radius: 22px;
  padding: 1rem 1.15rem;
}
.metric-label {
  color: var(--text-muted);
  font-size: 0.85rem;
  margin-bottom: 0.6rem;
}
.metric-value {
  font-size: 2rem;
  font-weight: 800;
  color: var(--white);
}
.metric-delta {
  font-size: 0.9rem;
  font-weight: 700;
  margin-top: 0.35rem;
}
.delta-good { color: #6ee7b7; }
.delta-bad { color: #fca5a5; }
.delta-warn { color: #fcd34d; }
.section-title {
  font-size: 1rem;
  font-weight: 800;
  margin-bottom: 0.75rem;
  color: var(--white);
}
.alert-item {
  border-bottom: 1px solid rgba(255,255,255,0.08);
  padding: 0.75rem 0;
}
.alert-item:last-child { border-bottom: 0; }
.alert-title { font-weight: 800; font-size: 0.95rem; }
.alert-text { color: var(--text-soft); font-size: 0.88rem; line-height: 1.5; }
.small-note { color: var(--text-muted); font-size: 0.82rem; }
div[data-testid="stMetric"] {
  background: transparent !important;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--border);
  border-radius: 18px;
  overflow: hidden;
}
.stTabs [data-baseweb="tab-list"] {
  gap: 0.4rem;
}
.stTabs [data-baseweb="tab"] {
  background: rgba(255,255,255,0.03);
  border-radius: 14px;
  color: var(--text-soft);
  border: 1px solid var(--border);
}
.stTabs [aria-selected="true"] {
  background: rgba(250,204,21,0.12) !important;
  border-color: rgba(250,204,21,0.18) !important;
  color: var(--white) !important;
}
</style>
"""

st.markdown(THEME_CSS, unsafe_allow_html=True)

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS teams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        region TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        city TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        channel TEXT NOT NULL,
        team_id INTEGER NOT NULL,
        location_id INTEGER NOT NULL,
        owner TEXT,
        status TEXT NOT NULL,
        response_minutes INTEGER,
        contacted INTEGER NOT NULL DEFAULT 0,
        follow_up_48h INTEGER NOT NULL DEFAULT 0,
        proposal_sent INTEGER NOT NULL DEFAULT 0,
        sale_closed INTEGER NOT NULL DEFAULT 0,
        value_eur REAL NOT NULL,
        risk_level TEXT NOT NULL,
        stale_days INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(team_id) REFERENCES teams(id),
        FOREIGN KEY(location_id) REFERENCES locations(id)
    );

    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        severity TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        team_id INTEGER,
        location_id INTEGER,
        resolved INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(team_id) REFERENCES teams(id),
        FOREIGN KEY(location_id) REFERENCES locations(id)
    );
    """)
    conn.commit()

    teams = cur.execute("SELECT COUNT(*) AS n FROM teams").fetchone()["n"]
    if teams == 0:
        cur.executemany(
            "INSERT INTO teams (name, region) VALUES (?, ?)",
            [
                ("Operações Norte", "Norte"),
                ("Serviço Técnico", "Centro"),
                ("Logística Central", "Lisboa"),
                ("Backoffice", "Lisboa"),
                ("Equipa Sul", "Sul"),
            ],
        )
        cur.executemany(
            "INSERT INTO locations (name, city) VALUES (?, ?)",
            [
                ("Oficina Norte", "Porto"),
                ("Centro Lisboa", "Lisboa"),
                ("Unidade Sul", "Faro"),
                ("Showroom Braga", "Braga"),
            ],
        )
        conn.commit()

    leads_count = cur.execute("SELECT COUNT(*) AS n FROM leads").fetchone()["n"]
    if leads_count == 0:
        seed_demo_data(conn)
    conn.close()

def seed_demo_data(conn):
    cur = conn.cursor()
    random.seed(42)
    channels = ["Site", "Standvirtual", "WhatsApp", "Telefone", "Meta Ads", "Referral"]
    owners = ["Ana Costa", "Rui Silva", "Marta Alves", "Tiago Sousa", None]
    statuses = ["Novo", "Contactado", "Proposta", "Fechado", "Perdido"]
    risk_levels = ["Baixo", "Médio", "Alto"]

    now = datetime.now()

    for i in range(240):
        created = now - timedelta(hours=random.randint(1, 24*25))
        contacted = random.choice([0, 1, 1, 1])
        follow_up = 1 if contacted and random.random() > 0.28 else 0
        proposal = 1 if follow_up and random.random() > 0.55 else 0
        sale = 1 if proposal and random.random() > 0.72 else 0

        response_minutes = None
        if contacted:
            response_minutes = random.randint(3, 140)

        if sale:
            status = "Fechado"
        elif proposal:
            status = "Proposta"
        elif contacted:
            status = "Contactado"
        else:
            status = "Novo"

        if response_minutes is None:
            stale_days = random.randint(0, 9)
        else:
            stale_days = random.randint(0, 4)

        owner = random.choice(owners)
        risk = random.choices(risk_levels, weights=[0.48, 0.34, 0.18])[0]
        value = round(random.uniform(4500, 42000), 2)

        cur.execute(
            """
            INSERT INTO leads (
                created_at, channel, team_id, location_id, owner, status,
                response_minutes, contacted, follow_up_48h, proposal_sent,
                sale_closed, value_eur, risk_level, stale_days
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created.isoformat(),
                random.choice(channels),
                random.randint(1, 5),
                random.randint(1, 4),
                owner,
                status,
                response_minutes,
                contacted,
                follow_up,
                proposal,
                sale,
                value,
                risk,
                stale_days,
            ),
        )

    alert_titles = [
        ("critical", "SLA ultrapassado", "Lead quente sem contacto há mais de 60 minutos."),
        ("warning", "Backlog elevado", "Validação documental acima do limite nas últimas 4 horas."),
        ("warning", "Sem owner", "Existem leads sem responsável atribuído no turno atual."),
        ("critical", "Exceção crítica", "Inconsistência entre CRM e exportação DMS."),
        ("info", "SLA recuperado", "Equipa Sul normalizou 8 processos críticos nas últimas 2 horas."),
    ]

    for idx, (severity, title, desc) in enumerate(alert_titles, start=1):
        cur.execute(
            """
            INSERT INTO alerts (created_at, severity, title, description, team_id, location_id, resolved)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                (now - timedelta(minutes=idx * 35)).isoformat(),
                severity,
                title,
                desc,
                random.randint(1, 5),
                random.randint(1, 4),
                0 if severity != "info" else 1,
            ),
        )
    conn.commit()

def load_df(query, params=None):
    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params or {})
    conn.close()
    return df

def kpis(period_days=7):
    query = """
    WITH base AS (
        SELECT *
        FROM leads
        WHERE datetime(created_at) >= datetime('now', :period)
    )
    SELECT
        COUNT(*) AS total_leads,
        SUM(CASE WHEN owner IS NULL THEN 1 ELSE 0 END) AS sem_owner,
        SUM(CASE WHEN response_minutes IS NULL OR response_minutes > 30 THEN 1 ELSE 0 END) AS fora_sla,
        SUM(CASE WHEN risk_level = 'Alto' THEN 1 ELSE 0 END) AS alertas_criticos,
        ROUND(AVG(CASE WHEN response_minutes IS NOT NULL THEN response_minutes END), 1) AS resposta_media,
        ROUND(100.0 * AVG(contacted), 1) AS taxa_contacto,
        ROUND(100.0 * AVG(follow_up_48h), 1) AS taxa_followup,
        ROUND(100.0 * AVG(proposal_sent), 1) AS taxa_proposta,
        ROUND(100.0 * AVG(sale_closed), 1) AS taxa_fecho,
        ROUND(SUM(value_eur), 0) AS pipeline_valor
    FROM base
    """
    period = f"-{period_days} day"
    df = load_df(query, {"period": period})
    return df.iloc[0].to_dict()

def previous_kpis(period_days=7):
    query = """
    WITH base AS (
        SELECT *
        FROM leads
        WHERE datetime(created_at) >= datetime('now', :start_period)
          AND datetime(created_at) < datetime('now', :end_period)
    )
    SELECT
        COUNT(*) AS total_leads,
        SUM(CASE WHEN owner IS NULL THEN 1 ELSE 0 END) AS sem_owner,
        SUM(CASE WHEN response_minutes IS NULL OR response_minutes > 30 THEN 1 ELSE 0 END) AS fora_sla,
        SUM(CASE WHEN risk_level = 'Alto' THEN 1 ELSE 0 END) AS alertas_criticos,
        ROUND(AVG(CASE WHEN response_minutes IS NOT NULL THEN response_minutes END), 1) AS resposta_media,
        ROUND(100.0 * AVG(contacted), 1) AS taxa_contacto
    FROM base
    """
    return load_df(
        query,
        {
            "start_period": f"-{period_days * 2} day",
            "end_period": f"-{period_days} day",
        },
    ).iloc[0].to_dict()

def delta_str(current, previous, inverse=False, suffix=""):
    if previous in (None, 0) or pd.isna(previous):
        return "—", "delta-warn"
    diff = current - previous
    pct = (diff / previous) * 100
    good = diff < 0 if inverse else diff > 0
    css = "delta-good" if good else "delta-bad"
    sign = "+" if diff >= 0 else ""
    if suffix:
        return f"{sign}{diff:.1f}{suffix} ({sign}{pct:.1f}%)", css
    return f"{sign}{diff:.0f} ({sign}{pct:.1f}%)", css

def plot_style(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.02)",
        font_color="rgba(255,255,255,0.92)",
        margin=dict(l=18, r=18, t=30, b=18),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)")
    return fig

init_db()

st.markdown(
    """
    <div class="main-title">
      A operação cresce.<br><span class="gold">O controlo não pode falhar.</span>
    </div>
    <div class="subtitle">
      Dashboard operacional real em Python, ligado a base de dados SQLite, desenhado no mesmo
      padrão visual da NetBizControl. O foco aqui está no MVP certo: Lead Control, Pipeline Execution,
      SLAs, alertas e qualidade de dados.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## NetBizControl")
    st.caption("Command Center • MVP operacional")
    period_days = st.selectbox("Período", [1, 7, 14, 30], index=1)
    st.markdown("---")
    st.markdown("### Dados")
    if st.button("Recriar base demo"):
        if DB_PATH.exists():
            DB_PATH.unlink()
        init_db()
        st.success("Base demo recriada.")
        st.rerun()

    st.markdown("### Como trocar pela tua base")
    st.markdown(
        """
        1. Mantém o mesmo schema ou adapta as queries.  
        2. Troca `DB_PATH` pela tua ligação real.  
        3. Liga CRM / DMS / CSV / API nos loaders.  
        4. Nunca metas o dashboard à frente da qualidade dos dados.
        """
    )

current = kpis(period_days)
previous = previous_kpis(period_days)

m1_delta, m1_css = delta_str(current["fora_sla"], previous["fora_sla"], inverse=True)
m2_delta, m2_css = delta_str(current["sem_owner"], previous["sem_owner"], inverse=True)
m3_delta, m3_css = delta_str(current["alertas_criticos"], previous["alertas_criticos"], inverse=True)
m4_delta, m4_css = delta_str(current["taxa_contacto"], previous["taxa_contacto"], suffix="pp")

metric_cols = st.columns(4)
metric_data = [
    ("Processos fora de SLA", int(current["fora_sla"] or 0), m1_delta, m1_css),
    ("Tarefas sem responsável", int(current["sem_owner"] or 0), m2_delta, m2_css),
    ("Alertas críticos", int(current["alertas_criticos"] or 0), m3_delta, m3_css),
    ("Taxa de contacto", f'{current["taxa_contacto"] or 0:.1f}%', m4_delta, m4_css),
]

for col, (label, value, delta, css) in zip(metric_cols, metric_data):
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
              <div class="metric-label">{label}</div>
              <div class="metric-value">{value}</div>
              <div class="metric-delta {css}">{delta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

left, right = st.columns([1.25, 0.75])

with left:
    tab1, tab2, tab3 = st.tabs(["Execução operacional", "Pipeline", "Receita"])

    with tab1:
        funnel_df = load_df(
            """
            SELECT
                COUNT(*) AS ativos,
                SUM(CASE WHEN status = 'Novo' THEN 1 ELSE 0 END) AS novos,
                SUM(CASE WHEN status = 'Contactado' THEN 1 ELSE 0 END) AS contactados,
                SUM(CASE WHEN status = 'Proposta' THEN 1 ELSE 0 END) AS propostas,
                SUM(CASE WHEN status = 'Fechado' THEN 1 ELSE 0 END) AS fechados,
                SUM(CASE WHEN response_minutes IS NULL OR response_minutes > 30 THEN 1 ELSE 0 END) AS atraso,
                SUM(CASE WHEN stale_days >= 7 THEN 1 ELSE 0 END) AS bloqueados
            FROM leads
            WHERE datetime(created_at) >= datetime('now', ?)
            """,
            [f"-{period_days} day"]
        )
        funnel = funnel_df.iloc[0]
        funnel_chart_df = pd.DataFrame(
            {
                "Etapa": ["Novos", "Contactados", "Propostas", "Fechados"],
                "Quantidade": [funnel["novos"], funnel["contactados"], funnel["propostas"], funnel["fechados"]],
            }
        )
        fig = px.funnel(funnel_chart_df, x="Quantidade", y="Etapa")
        plot_style(fig)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            f"""
            <div class="glass-card">
              <div class="section-title">Leitura executiva</div>
              <div class="small-note">
                Ativos: <strong>{int(funnel["ativos"])}</strong> • Em atraso: <strong>{int(funnel["atraso"])}</strong> •
                Bloqueados: <strong>{int(funnel["bloqueados"])}</strong> •
                Pipeline estimado: <strong>{current["pipeline_valor"]:,.0f} €</strong>
              </div>
            </div>
            """.replace(",", "."),
            unsafe_allow_html=True,
        )

    with tab2:
        team_df = load_df(
            """
            SELECT t.name AS equipa,
                   COUNT(*) AS leads,
                   ROUND(AVG(CASE WHEN l.response_minutes IS NOT NULL THEN l.response_minutes END), 1) AS resposta_media,
                   SUM(CASE WHEN l.response_minutes IS NULL OR l.response_minutes > 30 THEN 1 ELSE 0 END) AS fora_sla
            FROM leads l
            JOIN teams t ON t.id = l.team_id
            WHERE datetime(l.created_at) >= datetime('now', ?)
            GROUP BY t.name
            ORDER BY fora_sla DESC, leads DESC
            """,
            [f"-{period_days} day"]
        )
        fig = px.bar(team_df, x="equipa", y="fora_sla", hover_data=["leads", "resposta_media"])
        plot_style(fig)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(team_df, use_container_width=True, hide_index=True)

    with tab3:
        revenue_df = load_df(
            """
            SELECT substr(created_at, 1, 10) AS dia,
                   ROUND(SUM(value_eur), 0) AS pipeline_eur,
                   SUM(sale_closed) AS vendas
            FROM leads
            WHERE datetime(created_at) >= datetime('now', ?)
            GROUP BY substr(created_at, 1, 10)
            ORDER BY dia
            """,
            [f"-{period_days} day"]
        )
        fig = px.line(revenue_df, x="dia", y="pipeline_eur", markers=True)
        plot_style(fig)
        st.plotly_chart(fig, use_container_width=True)

with right:
    alerts_df = load_df(
        """
        SELECT a.created_at, a.severity, a.title, a.description, t.name AS equipa, l.name AS local
        FROM alerts a
        LEFT JOIN teams t ON t.id = a.team_id
        LEFT JOIN locations l ON l.id = a.location_id
        WHERE a.resolved = 0
        ORDER BY datetime(a.created_at) DESC
        LIMIT 6
        """
    )

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Atividade em tempo real</div>', unsafe_allow_html=True)
    if alerts_df.empty:
        st.caption("Sem alertas ativos.")
    else:
        for _, row in alerts_df.iterrows():
            sev = row["severity"]
            icon = {"critical": "🔴", "warning": "🟠", "info": "🟢"}.get(sev, "🔵")
            st.markdown(
                f"""
                <div class="alert-item">
                  <div class="alert-title">{icon} {row["title"]}</div>
                  <div class="alert-text">{row["description"]}</div>
                  <div class="small-note">{row["equipa"] or "—"} • {row["local"] or "—"}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown('</div>', unsafe_allow_html=True)

    risk_df = load_df(
        """
        SELECT t.name AS equipa,
               ROUND(100.0 * AVG(CASE
                   WHEN l.risk_level = 'Alto' THEN 1
                   WHEN l.risk_level = 'Médio' THEN 0.5
                   ELSE 0.2 END), 1) AS risco_indice
        FROM leads l
        JOIN teams t ON t.id = l.team_id
        WHERE datetime(l.created_at) >= datetime('now', ?)
        GROUP BY t.name
        ORDER BY risco_indice DESC
        """,
        [f"-{period_days} day"]
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Risco por equipa</div>', unsafe_allow_html=True)
    for _, row in risk_df.iterrows():
        risk = row["risco_indice"]
        if risk >= 55:
            level = "Alto"
            emoji = "🔴"
        elif risk >= 35:
            level = "Médio"
            emoji = "🟠"
        else:
            level = "Baixo"
            emoji = "🟢"
        st.markdown(
            f"""
            <div class="alert-item">
              <div class="alert-title">{emoji} {row["equipa"]}</div>
              <div class="small-note">Índice: {risk:.1f} • Nível: {level}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("## Qualidade de dados")

dq_col1, dq_col2 = st.columns(2)

with dq_col1:
    dq_df = load_df(
        """
        SELECT
            SUM(CASE WHEN owner IS NULL THEN 1 ELSE 0 END) AS sem_owner,
            SUM(CASE WHEN response_minutes IS NULL THEN 1 ELSE 0 END) AS sem_resposta_registada,
            SUM(CASE WHEN channel = '' OR channel IS NULL THEN 1 ELSE 0 END) AS sem_canal,
            SUM(CASE WHEN value_eur <= 0 THEN 1 ELSE 0 END) AS valor_invalido
        FROM leads
        WHERE datetime(created_at) >= datetime('now', ?)
        """,
        [f"-{period_days} day"]
    )
    dq_long = dq_df.T.reset_index()
    dq_long.columns = ["Regra", "Falhas"]
    fig = px.bar(dq_long, x="Regra", y="Falhas")
    plot_style(fig)
    st.plotly_chart(fig, use_container_width=True)

with dq_col2:
    aging_df = load_df(
        """
        SELECT
            CASE
                WHEN stale_days = 0 THEN '0d'
                WHEN stale_days BETWEEN 1 AND 2 THEN '1-2d'
                WHEN stale_days BETWEEN 3 AND 5 THEN '3-5d'
                ELSE '7d+'
            END AS aging_bucket,
            COUNT(*) AS total
        FROM leads
        WHERE datetime(created_at) >= datetime('now', ?)
        GROUP BY aging_bucket
        ORDER BY total DESC
        """,
        [f"-{period_days} day"]
    )
    fig = px.pie(aging_df, names="aging_bucket", values="total", hole=0.58)
    plot_style(fig)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("## Leads recentes")
recent_df = load_df(
    """
    SELECT substr(l.created_at, 1, 16) AS criado_em,
           l.channel AS canal,
           t.name AS equipa,
           loc.name AS local,
           COALESCE(l.owner, 'Sem owner') AS owner,
           l.status,
           COALESCE(l.response_minutes, -1) AS resposta_min,
           l.risk_level AS risco,
           ROUND(l.value_eur, 0) AS valor_eur
    FROM leads l
    JOIN teams t ON t.id = l.team_id
    JOIN locations loc ON loc.id = l.location_id
    ORDER BY datetime(l.created_at) DESC
    LIMIT 25
    """
)
recent_df["resposta_min"] = recent_df["resposta_min"].apply(lambda x: "—" if x == -1 else int(x))
st.dataframe(recent_df, use_container_width=True, hide_index=True)
