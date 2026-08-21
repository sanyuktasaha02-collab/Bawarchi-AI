import os
import streamlit as st
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

# 1. Streamlit Page Configuration (MUST be the first Streamlit command)
st.set_page_config(
    page_title="Bawarchi AI",
    page_icon="🍳",
    layout="centered"
)

# 2. Load Environment Variables (if needed)
load_dotenv()

# 3. Vibrant Custom Styling (CSS)
custom_css = """
<style>
    /* Background & Global Fonts */
    .stApp {
        background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 50%, #fee2e2 100%);
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }

    /* Main App Header Banner */
    .main-header {
        background: linear-gradient(120deg, #ea580c, #dc2626, #db2777);
        padding: 2.2rem 1.5rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(234, 88, 12, 0.35);
    }
    .main-header h1 {
        color: #ffffff !important;
        font-size: 2.4rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #fef08a;
        font-size: 1.05rem;
        margin-top: 0.5rem;
        font-weight: 500;
    }

    /* Input Card Container */
    .input-container {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        padding: 1.8rem;
        border-radius: 18px;
        border: 1px solid #fed7aa;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.04);
        margin-bottom: 1.5rem;
    }

    /* Result Card Styling */
    .recipe-card {
        background: #ffffff;
        border-radius: 20px;
        padding: 2rem;
        border-left: 8px solid #ea580c;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.07);
        margin-top: 2rem;
        margin-bottom: 1.5rem;
    }
    .recipe-title {
        color: #9a3412;
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 0.3rem;
    }
    .time-badge {
        display: inline-block;
        background: #ffedd5;
        color: #c2410c;
        font-weight: 700;
        padding: 0.4rem 1rem;
        border-radius: 9999px;
        font-size: 0.9rem;
        margin-bottom: 1rem;
        border: 1px solid #fdba74;
    }
    .recipe-summary {
        font-style: italic;
        color: #4b5563;
        font-size: 1.05rem;
        margin: 0;
    }

    /* Ingredient Badges */
    .ingredient-item {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #166534;
        padding: 0.55rem 0.9rem;
        border-radius: 12px;
        margin: 0.35rem 0;
        font-weight: 500;
        display: flex;
        align-items: center;
    }

    /* Instruction Steps */
    .step-item {
        background: #eff6ff;
        border-left: 4px solid #3b82f6;
        padding: 0.85rem 1.1rem;
        border-radius: 0 12px 12px 0;
        margin: 0.6rem 0;
        color: #1e3a8a;
    }
    .step-num {
        font-weight: 800;
        color: #2563eb;
        margin-right: 0.4rem;
    }

    /* Primary Button Customization */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #f97316, #ef4444);
        color: white;
        font-weight: 700;
        font-size: 1.1rem;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        border: none;
        width: 100%;
        box-shadow: 0 6px 16px rgba(249, 115, 22, 0.4);
        transition: all 0.2s ease-in-out;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(249, 115, 22, 0.6);
        background: linear-gradient(90deg, #ea580c, #dc2626);
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# 4. Header Banner
st.markdown("""
<div class="main-header">
    <h1>🍳 Bawarchi AI</h1>
    <p>Apka personal digital khansama - Turn simple ingredients into delicacies!</p>
</div>
""", unsafe_allow_html=True)

# 5. Clean Pydantic Structured Schema (Image keyword field removed)
class Recipe(BaseModel):
    title: str = Field(description="Catchy name of the recipe")
    cooking_time_minutes: int = Field(description="Estimated cooking time in minutes")
    summary: str = Field(description="A mouth-watering description of the dish")
    ingredients: list[str] = Field(description="Ingredients list with measurements")
    instructions: list[str] = Field(description="Step-by-step directions")

# 6. Sidebar Controls
st.sidebar.markdown("### ⚙️ Engine Settings")
model_name = st.sidebar.selectbox(
    "Active Local Model",
    options=["llama3:latest", "gemma2", "gemma:2b"],
    index=0
)
st.sidebar.caption("⚡ Powered by local Ollama on your Mac.")

# 7. User Input Panel
st.markdown('<div class="input-container">', unsafe_allow_html=True)

available_ingredients = st.text_area(
    "🥕 Ingredients in Your Kitchen",
    placeholder="e.g., paneer, tomatoes, garlic, butter, cream, chili",
    help="Add anything you want to cook with."
)

col1, col2 = st.columns([1, 1])

with col1:
    excluded_ingredients = st.text_input(
        "🚫 Exclude / Allergies",
        placeholder="e.g., nuts, onions, dairy"
    )

with col2:
    max_time = st.slider("⏱️ Max Prep & Cook Time (mins)", 5, 120, 30, step=5)

st.markdown('</div>', unsafe_allow_html=True)

# 8. Generation Action
if st.button("🔥 Craft My Recipe", type="primary"):
    if not available_ingredients.strip():
        st.warning("⚠️ Please provide at least one ingredient to get started.")
    else:
        with st.spinner("🧑‍🍳 Bawarchi is creating your recipe..."):
            try:
                # Initialize Local Ollama
                llm = ChatOllama(
                    model=model_name,
                    temperature=0.7
                )

                structured_llm = llm.with_structured_output(Recipe)

                prompt_template = ChatPromptTemplate.from_messages([
                    (
                        "system",
                        "You are an award-winning creative chef. Generate a delicious, concise recipe tailored strictly to the constraints provided."
                    ),
                    (
                        "human",
                        """Generate a recipe fitting:
- Ingredients available: {ingredients}
- Strictly forbidden ingredients: {exclusions}
- Maximum cooking time limit: {max_time} minutes"""
                    )
                ])

                chain = prompt_template | structured_llm
                recipe: Recipe = chain.invoke({
                    "ingredients": available_ingredients,
                    "exclusions": excluded_ingredients.strip() if excluded_ingredients.strip() else "None",
                    "max_time": max_time
                })

                # Visual Output Card
                st.markdown(f"""
                <div class="recipe-card">
                    <div class="recipe-title">{recipe.title}</div>
                    <div class="time-badge">⏱️ Ready in ~{recipe.cooking_time_minutes} minutes</div>
                    <div class="recipe-summary">"{recipe.summary}"</div>
                </div>
                """, unsafe_allow_html=True)

                # Ingredients & Instructions Columns
                c1, c2 = st.columns([1, 1.2])

                with c1:
                    st.markdown("### 🛒 Pantry Checklist")
                    for ing in recipe.ingredients:
                        st.markdown(f'<div class="ingredient-item">✨ {ing}</div>', unsafe_allow_html=True)

                with c2:
                    st.markdown("### 👨‍🍳 Culinary Steps")
                    for idx, step in enumerate(recipe.instructions, 1):
                        st.markdown(
                            f'<div class="step-item"><span class="step-num">Step {idx}:</span> {step}</div>',
                            unsafe_allow_html=True
                        )

            except Exception as e:
                st.error(f"❌ Error generating recipe: {str(e)}")