import streamlit as st
import pandas as pd
from datetime import datetime
import random
import os
import json

try:
    from supabase import create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="Campusly — Smart Campus Help Desk & Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------- SUBTLE WHIMSICAL DOODLE THEME CSS --------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Patrick+Hand&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Subtle whimsical notebook-dot + hand-drawn SVG doodle background */
    .stApp {
        background-color: #FAFBFD;
        background-image:
            radial-gradient(#CBD5E1 0.85px, transparent 0.85px),
            url("data:image/svg+xml,%3Csvg width='260' height='260' viewBox='0 0 260 260' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%2393C5FD' stroke-width='1.35' stroke-linecap='round' stroke-linejoin='round' opacity='0.34'%3E%3C!-- Tiny paper airplane --%3E%3Cpath d='M36 44 L64 32 L52 58 L46 48 Z M46 48 L64 32'/%3E%3C!-- Tiny four-point sparkle --%3E%3Cpath d='M205 38 Q208 48 218 51 Q208 54 205 64 Q202 54 192 51 Q202 48 205 38 Z'/%3E%3C!-- Tiny loop-de-loop squiggle --%3E%3Cpath d='M28 195 C42 182, 56 205, 45 212 C35 218, 46 186, 68 196'/%3E%3C!-- Tiny graduation cap doodle --%3E%3Cpath d='M185 188 L208 178 L231 188 L208 198 Z M193 193 L193 204 C193 208 223 208 223 204 L223 193 M231 188 L231 203'/%3E%3C!-- Tiny star --%3E%3Cpath d='M126 116 L129 124 L137 124 L131 129 L133 137 L126 132 L119 137 L121 129 L115 124 L123 124 Z'/%3E%3C/g%3E%3C/svg%3E");
        background-size: 22px 22px, 260px 260px;
        background-position: 0 0, 14px 18px;
    }

    /* Responsive container padding for both mobile and desktop */
    section[data-testid="stMain"] > div[data-testid="stMainBlockContainer"] {
        max-width: 1200px;
        padding-top: 1.2rem;
        padding-left: 1rem;
        padding-right
