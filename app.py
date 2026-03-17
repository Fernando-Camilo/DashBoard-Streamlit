import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import ast

# CONFIG
st.set_page_config(page_title="🎬 Qual filme assistir hoje?", layout="wide")

# ESTILO
st.markdown("""
<style>
.stButton>button {
    background-color: #e50914;
    color: white;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# HEADER
st.title("🎬 Qual filme assistir hoje?")
st.markdown("Descubra seu próximo filme em segundos 🍿")

st.caption("Desenvolvido por: Marcos Daniel, Fernando, Pedro, Leandro e Leonardo")

# -------- API TMDB (para pôster) --------
API_KEY = "019042924c11c6ac9e07a4ef09d28e7c"  # 🔴 coloque sua chave do TMDB

def buscar_poster(titulo):
    try:
        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={titulo}"
        data = requests.get(url).json()
        poster_path = data['results'][0]['poster_path']
        return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except:
        return None

# -------- LOAD DATA --------
@st.cache_data
def load_data():
    df = pd.read_csv('movies_metadata.csv', low_memory=False)

    df['release_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
    df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce')
    df['runtime'] = pd.to_numeric(df['runtime'], errors='coerce')

    # converter gênero corretamente
    def extrair_generos(texto):
        try:
            lista = ast.literal_eval(texto)
            return [g['name'] for g in lista]
        except:
            return []

    df['genres_list'] = df['genres'].apply(extrair_generos)

    return df.dropna(subset=['title', 'vote_average', 'release_year', 'runtime'])

df = load_data()

# -------- SIDEBAR --------
st.sidebar.header("🎯 Filtros")

# pegar todos os gêneros únicos
todos_generos = sorted(set(g for lista in df['genres_list'] for g in lista))

genero_sel = st.sidebar.multiselect("🎭 Gêneros", todos_generos)

nota_min = st.sidebar.slider("⭐ Nota mínima", 0.0, 10.0, 7.0)

duracao_max = st.sidebar.slider("⏱ Duração máxima", 30, 300, 150)

ano_min, ano_max = st.sidebar.slider(
    "📅 Ano",
    int(df['release_year'].min()),
    int(df['release_year'].max()),
    (2000, 2020)
)

busca = st.sidebar.text_input("🔎 Buscar filme")

# -------- FILTRO --------
df_filtrado = df[
    (df['vote_average'] >= nota_min) &
    (df['runtime'] <= duracao_max) &
    (df['release_year'].between(ano_min, ano_max))
]

if genero_sel:
    df_filtrado = df_filtrado[
        df_filtrado['genres_list'].apply(lambda x: any(g in x for g in genero_sel))
    ]

if busca:
    df_filtrado = df_filtrado[df_filtrado['title'].str.contains(busca, case=False)]

# -------- ABAS --------
tab1, tab2, tab3 = st.tabs(["🎬 Recomendações", "🏆 Top 5", "📊 Análises"])

# -------- TAB 1 --------
with tab1:
    st.subheader("🎥 Filmes para você")

    if st.button("✨ Me surpreenda!"):
        if not df_filtrado.empty:
            filme = df_filtrado.sample(1).iloc[0]

            col1, col2 = st.columns([1,2])

            with col1:
                poster = buscar_poster(filme['title'])
                if poster:
                    st.image(poster)

            with col2:
                st.markdown(f"## {filme['title']}")
                st.write(f"⭐ {filme['vote_average']}")
                st.write(f"📅 {int(filme['release_year'])}")
                st.write(f"⏱ {filme['runtime']} min")

        else:
            st.warning("Nenhum filme encontrado!")

    st.dataframe(
        df_filtrado[['title', 'release_year', 'vote_average', 'runtime']]
        .sort_values(by="vote_average", ascending=False)
        .head(20),
        use_container_width=True
    )

# -------- TAB 2 --------
with tab2:
    st.subheader("🏆 Top 5 melhores filmes")

    top5 = df_filtrado.sort_values(by="vote_average", ascending=False).head(5)

    for i, row in top5.iterrows():
        col1, col2 = st.columns([1,3])

        with col1:
            poster = buscar_poster(row['title'])
            if poster:
                st.image(poster)

        with col2:
            st.markdown(f"### {row['title']}")
            st.write(f"⭐ {row['vote_average']} | 📅 {int(row['release_year'])}")

# -------- TAB 3 --------
with tab3:
    st.subheader("📊 Análises")

    col1, col2 = st.columns(2)

    fig1 = px.histogram(df_filtrado, x="vote_average", title="Distribuição de notas")
    col1.plotly_chart(fig1, use_container_width=True)

    fig2 = px.scatter(df_filtrado, x="popularity", y="vote_average",
                      title="Popularidade vs Nota")
    col2.plotly_chart(fig2, use_container_width=True)

    fig3 = px.histogram(df_filtrado, x="release_year",
                        title="Filmes por ano")
    st.plotly_chart(fig3, use_container_width=True)