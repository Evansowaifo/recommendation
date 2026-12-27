
from ast import literal_eval
from html import escape

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="CineMatch | Movie Discovery",
    page_icon="🎬",
    layout="wide"
)

# -------------------- CUSTOM CSS --------------------

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #E8EAE3;
    color: #303A36;
    font-family: 'DM Sans', sans-serif;
}

header, footer {visibility: hidden;}

.block-container {
    max-width: 1050px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

/* HERO */

.hero {
    background: #D9DED3;
    border: 1px solid #CDD3C7;
    border-radius: 22px;
    padding: 55px 35px;
    margin-bottom: 42px;
    position: relative;
    overflow: hidden;
}

.hero-tag {
    color: #607D65;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 18px;
}

.hero h1 {
    font-family: 'Outfit', sans-serif;
    font-size: clamp(42px, 6vw, 66px);
    line-height: 1.05;
    letter-spacing: -2px;
    color: #303A36;
    font-weight: 800;
    margin: 0;
}

.hero h1 span {color: #64836B;}

.hero p {
    color: #69736B;
    font-size: 16px;
    line-height: 1.7;
    max-width: 450px;
    margin-top: 18px;
}

.hero-decoration {
    position: absolute;
    right: 45px;
    top: 35px;
    font-size: 115px;
    opacity: 0.12;
}

/* SECTIONS */

.section-label {
    color: #64836B;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.section-title {
    font-family: 'Outfit', sans-serif;
    font-size: 27px;
    font-weight: 700;
    color: #303A36;
    margin-bottom: 20px;
}

/* SELECT */

div[data-baseweb="select"] > div {
    background: #F4F3EC;
    border: 1px solid #CDD3C7;
    border-radius: 12px;
    min-height: 52px;
}

/* BUTTON */

.stButton > button {
    background: #465F4B;
    color: #F4F3EC;
    border: 1px solid #465F4B;
    border-radius: 12px;
    height: 52px;
    font-size: 15px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #354B3A;
    border-color: #354B3A;
    color: white;
    transform: translateY(-2px);
}

/* MOVIE CARDS */

.movie-card {
    background: #F1F1E9;
    border: 1px solid #D5D9CE;
    border-radius: 17px;
    padding: 25px;
    min-height: 145px;
    margin-bottom: 16px;
    box-shadow: 0 4px 14px rgba(48,58,54,0.04);
    transition: 0.2s ease;
    overflow-wrap: anywhere;
}

.movie-card:hover {
    border-color: #829984;
    transform: translateY(-3px);
    box-shadow: 0 9px 20px rgba(48,58,54,0.08);
}

.movie-number {
    color: #64836B;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.movie-name {
    color: #303A36;
    font-family: 'Outfit', sans-serif;
    font-size: 19px;
    font-weight: 700;
    margin-top: 18px;
    line-height: 1.4;
}

/* EMPTY STATE */

.empty {
    background: #F1F1E9;
    border: 1px dashed #C4CCBF;
    border-radius: 16px;
    padding: 35px;
    text-align: center;
    color: #69736B;
}

/* FOOTER */

.footer {
    text-align: center;
    padding: 30px 10px;
    margin-top: 50px;
    border-top: 1px solid #CDD3C7;
    color: #788178;
    font-size: 12px;
    letter-spacing: 1px;
}

hr {border-color: #CDD3C7;}

@media (max-width: 640px) {
    .hero {
        padding: 38px 23px;
    }

    .hero-decoration {
        right: 15px;
        top: 15px;
        font-size: 65px;
    }
}
</style>
""")


# -------------------- LOAD DATA --------------------

@st.cache_data
def load_rules():
    rules = pd.read_csv("rules.csv")

    for col in ["antecedents", "consequents"]:
        rules[col] = rules[col].apply(literal_eval)

    return rules


rules = load_rules()

required_columns = {"antecedents", "consequents", "lift"}

if not required_columns.issubset(rules.columns):
    st.error("rules.csv is missing required columns.")
    st.stop()

movies = sorted({
    movie
    for items in rules["antecedents"]
    for movie in items
})

if not movies:
    st.error("No movies found in rules.csv.")
    st.stop()


# -------------------- HERO --------------------

st.html("""
<div class="hero">
    <div class="hero-tag">✦ CINEMATCH / MOVIE DISCOVERY</div>

    <h1>
        Find your next<br>
        <span>favorite movie.</span>
    </h1>

    <p>
        Great movies lead to more great movies.
        Tell us what you enjoy, and discover what to watch next.
    </p>

    <div class="hero-decoration">🎬</div>
</div>
""")


# -------------------- MOVIE SELECTION --------------------

st.html("""
<div class="section-label">01 / YOUR TASTE</div>
<div class="section-title">Which movie did you enjoy?</div>
""")

movie = st.selectbox(
    "Choose a movie",
    movies,
    label_visibility="collapsed",
    placeholder="Search for a movie..."
)

st.write("")

if st.button("✦  Discover Movies", use_container_width=True):

    matches = rules[
        rules["antecedents"].apply(lambda x: movie in x)
    ]

    matches = matches.sort_values(
        "lift",
        ascending=False
    )

    picks = list(dict.fromkeys(
        m
        for items in matches["consequents"]
        for m in items
        if m != movie
    ))

    st.session_state["recommendations"] = picks[:4]
    st.session_state["selected_movie"] = movie


# -------------------- RECOMMENDATIONS --------------------

if "recommendations" in st.session_state:

    st.divider()

    st.html("""
    <div class="section-label">02 / YOUR DISCOVERIES</div>
    <div class="section-title">Picked just for your taste ✨</div>
    """)

    st.caption(
        f"Based on your interest in "
        f"{st.session_state['selected_movie']}"
    )

    picks = st.session_state["recommendations"]

    if picks:

        col1, col2 = st.columns(2)

        for i, title in enumerate(picks):

            safe_title = escape(str(title))

            with (col1 if i % 2 == 0 else col2):

                st.html(f"""
                <div class="movie-card">
                    <div class="movie-number">
                        RECOMMENDATION {i + 1:02d}
                    </div>

                    <div class="movie-name">
                        🎬 &nbsp; {safe_title}
                    </div>
                </div>
                """)

    else:
        st.html("""
        <div class="empty">
            <h3>No recommendations found.</h3>
            Try selecting another movie.
        </div>
        """)


# -------------------- FOOTER --------------------

st.html("""
<div class="footer">
    CINEMATCH &nbsp; · &nbsp;
    POWERED BY ASSOCIATION RULE MINING
</div>
""")
