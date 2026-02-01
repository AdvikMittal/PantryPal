import streamlit as st
from datetime import date, timedelta
from database.db_manager import DatabaseManager
from services.image_scanner import ImageScanner
from services.recipe_generator import RecipeGenerator
from services.nutrition_analyzer import NutritionAnalyzer
from utils.helpers import days_until_expiry, format_expiry_warning

st.set_page_config(page_title="PantryPal AI", page_icon="🥗", layout="wide")

# Custom CSS for larger fonts
st.markdown("""
<style>
    .stApp {
        font-size: 18px;
    }
    .stTextInput > div > div > input {
        font-size: 16px;
    }
    .stSelectbox > div > div > div {
        font-size: 16px;
    }
    .stButton > button {
        font-size: 16px;
    }
    .stMarkdown {
        font-size: 18px;
    }
    h1 {
        font-size: 3rem !important;
    }
    h2 {
        font-size: 2.5rem !important;
    }
    h3 {
        font-size: 2rem !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize services
@st.cache_resource
def init_services():
    db = DatabaseManager()
    api_token = st.secrets.get("HUGGINGFACE_API_TOKEN", None) if hasattr(st, 'secrets') else None
    scanner = ImageScanner(api_token)
    recipe_gen = RecipeGenerator(api_token)
    nutrition = NutritionAnalyzer(api_token)
    return db, scanner, recipe_gen, nutrition

db, scanner, recipe_gen, nutrition = init_services()

# Theme toggle
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'

if st.button("🌓 Toggle Theme"):
    st.session_state.theme = 'dark' if st.session_state.theme == 'light' else 'light'
    st.rerun()

# Sidebar navigation
st.sidebar.title("🥗 PantryPal AI")
page = st.sidebar.radio("Navigate", ["Dashboard", "Add Ingredients", "My Pantry", "Recipe Generator"])

# Dashboard Page
if page == "Dashboard":
    st.title("📊 Dashboard")
    
    ingredients = db.get_all_ingredients()
    expiring_soon = db.get_expiring_soon(7)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Ingredients", len(ingredients))
    with col2:
        st.metric("Expiring This Week", len(expiring_soon))
    with col3:
        expired = len([i for i in ingredients if days_until_expiry(i['use_by_date']) < 0])
        st.metric("Expired Items", expired)
    
    if expiring_soon:
        st.subheader("⚠️ Items Expiring Soon")
        for item in expiring_soon:
            days = days_until_expiry(item['use_by_date'])
            st.warning(f"{format_expiry_warning(days)} - **{item['name']}** ({item['quantity']}) - Use by: {item['use_by_date']}")

# Add Ingredients Page
elif page == "Add Ingredients":
    st.title("➕ Add Ingredients")
    
    tab1, tab2 = st.tabs(["📷 Scan Photo", "✍️ Manual Entry"])
    
    with tab1:
        st.subheader("Upload a photo of your ingredients")
        uploaded_file = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png"])
        
        if uploaded_file:
            file_id = uploaded_file.file_id
            
            # Only process if it's a new file
            if 'last_uploaded_file_id' not in st.session_state or st.session_state['last_uploaded_file_id'] != file_id:
                st.session_state['last_uploaded_file_id'] = file_id
                
                st.image(uploaded_file, width=300)
                
                with st.spinner("Scanning image..."):
                    uploaded_file.seek(0)
                    image_bytes = uploaded_file.read()
                    detected, message = scanner.scan_image(image_bytes)
                    
                    if message:
                        if detected:
                            st.success(message)
                            st.session_state['detected_ingredients'] = detected
                            
                            # Automatically analyze nutrition for detected ingredients
                            if 'nutrition_cache' not in st.session_state:
                                st.session_state['nutrition_cache'] = {}
                            
                            with st.spinner("Analyzing nutrition..."):
                                for ing in detected:
                                    if ing not in st.session_state['nutrition_cache']:
                                        nutrition_data = nutrition.analyze_ingredient(ing, "1")
                                        st.session_state['nutrition_cache'][ing] = nutrition_data
                        else:
                            st.error(message)
                            st.info("💡 Tip: Use the Manual Entry tab to add ingredients directly.")
            else:
                st.image(uploaded_file, width=300)
        
        if 'detected_ingredients' in st.session_state:
            st.subheader("Add detected ingredients")
            for ing in st.session_state['detected_ingredients']:
                nutrition_data = st.session_state.get('nutrition_cache', {}).get(ing, {})
                
                # Display nutrition info if available
                if nutrition_data and "error" not in nutrition_data:
                    score = nutrition_data['health_score']
                    col_info1, col_info2 = st.columns([3, 1])
                    with col_info1:
                        st.info(f"🍎 **{ing.capitalize()}:** {nutrition_data['macros']}")
                    with col_info2:
                        if score >= 8:
                            st.success(f"🌟 {score}/10")
                        elif score >= 6:
                            st.info(f"👍 {score}/10")
                        else:
                            st.warning(f"⚠️ {score}/10")
                
                with st.form(f"form_{ing}"):
                    col1, col2, col3 = st.columns([2, 1, 2])
                    with col1:
                        name = st.text_input("Name", value=ing.capitalize())
                    with col2:
                        quantity = st.text_input("Quantity", value="1")
                    with col3:
                        use_by = st.date_input("Use by", value=date.today() + timedelta(days=7))
                    
                    if st.form_submit_button("Add"):
                        if db.add_ingredient(name, quantity, str(use_by)):
                            # Remove added ingredient from the list
                            st.session_state['detected_ingredients'].remove(ing)
                            if ing in st.session_state.get('nutrition_cache', {}):
                                del st.session_state['nutrition_cache'][ing]
                            st.success(f"Added {name}!")
                            st.rerun()
    
    with tab2:
        st.subheader("Manually add an ingredient")
        with st.form("manual_entry"):
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                name = st.text_input("Ingredient Name")
            with col2:
                quantity = st.text_input("Quantity", value="1")
            with col3:
                use_by = st.date_input("Use By Date", value=date.today() + timedelta(days=7))
            
            submitted = st.form_submit_button("Analyze & Add Ingredient")
            if submitted and name:
                with st.spinner("Analyzing nutrition..."):
                    nutrition_data = nutrition.analyze_ingredient(name, quantity)
                    
                    if "error" not in nutrition_data:
                        st.info(f"🍎 **Nutrition Info:**\n{nutrition_data['macros']}")
                        
                        score = nutrition_data['health_score']
                        if score >= 8:
                            st.success(f"🌟 Health Score: {score}/10 - Excellent choice!")
                        elif score >= 6:
                            st.info(f"👍 Health Score: {score}/10 - Good choice!")
                        else:
                            st.warning(f"⚠️ Health Score: {score}/10")
                        
                        if db.add_ingredient(name, quantity, str(use_by)):
                            st.success(f"✅ Added {name} to your pantry!")
                            st.rerun()
                    else:
                        st.error(f"Nutrition analysis failed: {nutrition_data['error']}")

# My Pantry Page
elif page == "My Pantry":
    st.title("🗄️ My Pantry")
    
    ingredients = db.get_all_ingredients()
    
    if not ingredients:
        st.info("Your pantry is empty. Add some ingredients to get started!")
    else:
        search = st.text_input("🔍 Search ingredients", "")
        
        filtered = [i for i in ingredients if search.lower() in i['name'].lower()] if search else ingredients
        
        for item in filtered:
            days = days_until_expiry(item['use_by_date'])
            
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1])
                
                with col1:
                    st.write(f"**{item['name']}**")
                with col2:
                    st.write(item['quantity'])
                with col3:
                    st.write(item['use_by_date'])
                with col4:
                    st.write(format_expiry_warning(days))
                with col5:
                    if st.button("🗑️", key=f"del_{item['id']}"):
                        if db.delete_ingredient(item['id']):
                            st.rerun()
                
                with st.expander(f"Edit {item['name']}"):
                    with st.form(f"edit_{item['id']}"):
                        new_name = st.text_input("Name", value=item['name'])
                        new_qty = st.text_input("Quantity", value=item['quantity'])
                        new_date = st.date_input("Use By", value=date.fromisoformat(item['use_by_date']))
                        
                        if st.form_submit_button("Update"):
                            if db.update_ingredient(item['id'], new_name, new_qty, str(new_date)):
                                st.success("Updated!")
                                st.rerun()
                
                st.divider()

# Recipe Generator Page
elif page == "Recipe Generator":
    st.title("👨‍🍳 Recipe Generator")
    
    ingredients = db.get_all_ingredients()
    
    if not ingredients:
        st.info("Add ingredients to your pantry first to generate recipes!")
    else:
        st.subheader("Your available ingredients:")
        ingredient_names = [i['name'] for i in ingredients]
        st.write(", ".join(ingredient_names))
        
        selected = st.multiselect("Select ingredients for recipe (or use all)", ingredient_names, default=ingredient_names)
        
        if st.button("🎲 Generate Recipe"):
            with st.spinner("Generating recipe..."):
                recipe = recipe_gen.generate_recipe(selected if selected else ingredient_names)
                st.subheader("Generated Recipe:")
                st.write(recipe)
                
                expiring = [i for i in ingredients if i['name'] in selected and days_until_expiry(i['use_by_date']) <= 3]
                if expiring:
                    st.info(f"💡 This recipe uses ingredients expiring soon: {', '.join([i['name'] for i in expiring])}")

st.sidebar.markdown("---")
st.sidebar.caption("💡 Reduce food waste, save money!")
