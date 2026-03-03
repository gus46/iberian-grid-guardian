import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import time

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Iberian Grid Guardian: Ultra Edition", layout="wide")

# --- 1. MODELAGEM GEOGRÁFICA E TÉCNICA ---
@st.cache_resource
def rede_iberica():
    G = nx.Graph()
    # Atributos: Posição, População (M), Latência (ms)
    nos = {
        "França (ENTSO-E)": {"pos": (2.5, 43.5), "pop": 0, "lat": 0},
        "Bilbao (Norte ES)": {"pos": (-2.9, 43.2), "pop": 1.1, "lat": 45},
        "Barcelona (Este ES)": {"pos": (2.1, 41.3), "pop": 5.6, "lat": 50},
        "Madrid (Hub)": {"pos": (-3.7, 40.4), "pop": 6.7, "lat": 120},
        "Porto": {"pos": (-8.6, 41.1), "pop": 1.7, "lat": 180},
        "Lisboa": {"pos": (-9.1, 38.7), "pop": 2.8, "lat": 160},
        "Sines (Geração)": {"pos": (-8.8, 37.9), "pop": 0.1, "lat": 200},
        "Sevilha (Sul ES)": {"pos": (-5.9, 37.3), "pop": 1.9, "lat": 140},
        "Valência": {"pos": (-0.3, 39.4), "pop": 2.5, "lat": 90}
    }
    for n, attr in nos.items(): G.add_node(n, **attr)
    
    ligacoes = [
        ("França (ENTSO-E)", "Bilbao (Norte ES)"), ("França (ENTSO-E)", "Barcelona (Este ES)"),
        ("Bilbao (Norte ES)", "Madrid (Hub)"), ("Barcelona (Este ES)", "Madrid (Hub)"),
        ("Madrid (Hub)", "Valência"), ("Madrid (Hub)", "Lisboa"), 
        ("Madrid (Hub)", "Sevilha (Sul ES)"), ("Sevilha (Sul ES)", "Sines (Geração)"), 
        ("Sines (Geração)", "Lisboa"), ("Lisboa", "Porto"), ("Porto", "Bilbao (Norte ES)")
    ]
    G.add_edges_from(ligacoes)
    return G

G = rede_iberica()

# --- 2. INTERFACE ---
st.title("🛡️ Iberian Grid Guardian: Ultra Geo-Resilience")
st.markdown("---")

col_map, col_dash = st.columns([2, 1])

with st.sidebar:
    st.header("⚙️ Painel de Comando")
    modo = st.radio("Estratégia de Resposta:", 
                    ["Colapso Tradicional (Proteção Física)", "Otimização Matemática (Grafos)"])
    iniciar = st.button("▶️ EXECUTAR STRESS TEST", use_container_width=True)
    st.info("💡 **Dica:** Repare na espessura das linhas. Se ficarem vermelhas e grossas, o sistema está em sobrecarga térmica.")

# --- 3. MOTOR DE RENDERIZAÇÃO ---
def plot_freq(historico, k):
    fig = go.Figure(go.Scatter(y=historico, mode='lines+markers', line=dict(color='#00ff00', width=3)))
    fig.update_layout(title="Batimento Frequencial (Hz)", height=200, template="plotly_dark", 
                      yaxis=dict(range=[46, 51]), margin=dict(l=10, r=10, t=40, b=10))
    return fig

def plot_geo_map(G, status, stress_level, k):
    pos = nx.get_node_attributes(G, 'pos')
    fig = go.Figure()

    # Desenhar Linhas com Sobrecarga Dinâmica
    for u, v in G.edges():
        color = "#555"
        width = 1.5
        # Se ambos os nós estiverem ON, verificar stress
        if status[u] == "ON" and status[v] == "ON":
            if stress_level > 0.7:
                color = "#e67e22" # Laranja (Aviso)
                width = 4
            if stress_level > 1.2:
                color = "#c0392b" # Vermelho (Sobrecarga)
                width = 7
        elif status[u] == "OFF" or status[v] == "OFF":
            color = "#222" # Linha morta
            width = 0.5
            
        fig.add_trace(go.Scattermapbox(
            lon=[pos[u][0], pos[v][0]], lat=[pos[u][1], pos[v][1]],
            mode='lines', line=dict(width=width, color=color), hoverinfo='none'
        ))

    # Desenhar Cidades
    node_colors = ["#2ecc71" if status[n]=="ON" else ("#e74c3c" if status[n]=="OFF" else "#f1c40f") for n in G.nodes()]
    fig.add_trace(go.Scattermapbox(
        lon=[pos[n][0] for n in G.nodes()], lat=[pos[n][1] for n in G.nodes()],
        mode='markers+text', marker=dict(size=20, color=node_colors),
        text=[n for n in G.nodes()], textposition="top right"
    ))

    fig.update_layout(
        mapbox=dict(style="carto-darkmatter", center=dict(lon=-4.0, lat=40.0), zoom=4.3),
        margin=dict(l=0, r=0, t=0, b=0), height=550, showlegend=False
    )
    return fig

# --- 4. CICLO DE SIMULAÇÃO ---
freq_hist = [50.0] * 10
status = {n: "ON" for n in G.nodes()}
stress = 0.5

with col_map: map_placeholder = st.empty()
with col_dash:
    freq_placeholder = st.empty()
    pop_metric = st.empty()
    recovery_metric = st.empty()
    stress_bar = st.empty()

if iniciar:
    for t in range(6):
        if t == 1: 
            status["França (ENTSO-E)"] = "OFF"; n_freq = 49.2; stress = 1.1 # Sobrecarga imediata
        elif t == 2:
            if modo == "Colapso Tradicional (Proteção Física)":
                status["Bilbao (Norte ES)"] = "OFF"; status["Barcelona (Este ES)"] = "OFF"
                n_freq = 48.1; stress = 1.8 # Stress extremo
            else:
                for n in ["Sevilha (Sul ES)", "Valência", "Porto"]: status[n] = "SACRIFICADO"
                n_freq = 49.7; stress = 0.6 # Alívio de carga
        elif t >= 3:
            if modo == "Colapso Tradicional (Proteção Física)":
                for n in G.nodes(): 
                    if n != "Sines (Geração)": status[n] = "OFF"
                n_freq = 46.5; stress = 0.0
            else: n_freq = 50.0; stress = 0.5
        else: n_freq = 50.0; stress = 0.5

        freq_hist.append(n_freq)
        map_placeholder.plotly_chart(plot_geo_map(G, status, stress, t), use_container_width=True, key=f"geo_{t}")
        freq_placeholder.plotly_chart(plot_freq(freq_hist, t), use_container_width=True, key=f"f_{t}")
        
        pop_off = sum([G.nodes[n]['pop'] for n in G.nodes() if status[n] != "ON"])
        pop_metric.metric("População s/ Energia", f"{pop_off:.1f}M")
        
        t_rep = "36 a 72 Horas" if (modo.startswith("Colapso") and t >= 3) else ("5 a 15 Minutos" if t >= 2 else "Estabilizado")
        recovery_metric.metric("Tempo Est. p/ Reposição", t_rep)
        
        # Barra de Stress Térmico das Linhas
        stress_val = min(stress/2, 1.0)
        stress_bar.progress(stress_val, text=f"Stress Térmico das Linhas: {int(stress_val*100)}%")
        time.sleep(1.2)
else:
    map_placeholder.plotly_chart(plot_geo_map(G, status, 0.5, "init"), use_container_width=True, key="geo_init")
    freq_placeholder.plotly_chart(plot_freq(freq_hist, "init"), use_container_width=True, key="f_init")

# --- 5. RELATÓRIO FINAL ---
st.divider()
st.header(f"🧐 Relatório de Resiliência: {modo}")
c1, c2 = st.columns([1.5, 1])

with c1:
    dados_final = []
    for n in G.nodes():
        if status[n] != "ON":
            tempo = G.nodes[n]['lat'] if modo.startswith("Colapso") else G.nodes[n]['lat'] // 4
            dados_final.append({"Nó": n, "Status": status[n], "Latência (ms)": f"{tempo} ms", "Prioridade": "Alta" if G.nodes[n]['pop'] > 2 else "Média"})
    st.table(dados_final)

with c2:
    if modo.startswith("Colapso"):
        st.error("### 🚨 FALHA SISTÉMICA")
        st.write("**Fenómeno:** Sobrecarga térmica em cascata. As linhas não aguentaram o desvio de carga e 'queimaram' (disparo de proteção).")
    else:
        st.success("### 💎 OTIMIZAÇÃO CONCLUÍDA")
        st.write("**Fenómeno:** O algoritmo removeu 25% da carga em 40ms. Isto manteve o stress das linhas principais abaixo do limite de segurança.")

st.caption("Iberian Grid Guardian v3.0 - Topologia de Redes e Engenharia de Resiliência")