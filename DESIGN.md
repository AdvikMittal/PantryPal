# PantryPal AI - Design Document

## Project Overview

**The Problem:**
The average household throws away hundreds of dollars in spoiled food every year. People forget what's in their fridge, overbuy groceries, and miss expiration dates.

**The Solution:**
PantryPal AI is a Streamlit app that helps users track their pantry ingredients and reduce food waste. Users can add ingredients by scanning photos or manual entry, track expiration dates, and get AI-generated recipe suggestions based on available ingredients.

**Target Users:**
Households looking to reduce food waste, save money, and make better use of existing ingredients.

**Value Proposition:**
Saves money, reduces waste, and helps sustainability—without requiring smart fridges or expensive hardware.

## Core Features

### 1. Ingredient Database Management
**Database Schema:**
- Ingredient name
- Quantity
- Use by date (expiration tracking)

### 2. Add Ingredients (Two Methods)

**Method A: Photo Scanning**
- User uploads/takes a photo of ingredients
- Free HuggingFace model API scans and identifies items
- Automatically populates database with detected ingredients

**Method B: Manual Entry**
- User-friendly UI for typing ingredient details
- Input fields: name, quantity, use by date

### 3. AI Recipe Generation
- Generate recipes based on current pantry inventory
- Uses free HuggingFace model API
- Prioritizes ingredients nearing expiration

### 4. Quick Edit & Delete
- Fast editing of ingredient quantities
- One-click delete functionality
- Intuitive ingredient management interface

## Technical Architecture

### Technology Stack
- **Frontend:** Streamlit
- **Backend:** Python
- **Database:** SQLite (local storage)
- **AI/ML APIs:** HuggingFace Inference API (free tier)
  - Image recognition model for ingredient scanning
  - Text generation model for recipe creation
- **Image Processing:** PIL/Pillow

### Project Structure
```
PantryPal/
├── streamlit_app.py          # Main application entry point
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── DESIGN.md                  # This design document
├── database/
│   ├── db_manager.py         # Database operations
│   └── pantry.db             # SQLite database
├── services/
│   ├── image_scanner.py      # HuggingFace image recognition
│   ├── recipe_generator.py   # HuggingFace recipe generation
│   └── ingredient_manager.py # Business logic for ingredients
└── utils/
    └── helpers.py            # Helper functions
```

### Data Model

**Ingredients Table:**
```sql
CREATE TABLE ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity TEXT NOT NULL,
    use_by_date DATE NOT NULL,
    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### API Integrations

**HuggingFace Inference API:**
- **Image Recognition:** For scanning ingredient photos
  - Model: BLIP or similar vision model for object detection
- **Recipe Generation:** For creating recipes from ingredients
  - Model: GPT-2, Flan-T5, or similar text generation model
- **Authentication:** API token stored in environment variables or Streamlit secrets

## User Interface Design

### Main Pages

1. **Dashboard/Home**
   - Overview of pantry inventory
   - Expiration warnings (items expiring soon)
   - Quick stats (total items, items expiring this week)

2. **Add Ingredients**
   - Tab 1: Photo upload with scan button
   - Tab 2: Manual entry form
   - Preview before adding to database

3. **My Pantry**
   - Searchable/filterable ingredient list
   - Inline edit for quantities
   - Delete buttons
   - Sort by expiration date

4. **Recipe Generator**
   - Button to generate recipes from current inventory
   - Display generated recipes
   - Option to select specific ingredients

### Key UI Components
- Ingredient cards with edit/delete actions
- Photo upload widget
- Expiration date picker
- Recipe display cards
- Alert badges for expiring items

## Implementation Phases

### Phase 1: Core Database & Manual Entry (MVP)
- [ ] Set up SQLite database with ingredients table
- [ ] Create database manager with CRUD operations
- [ ] Build manual ingredient entry form
- [ ] Display ingredient list with edit/delete functionality
- [ ] Basic Streamlit UI layout

### Phase 2: AI Integration
- [ ] Integrate HuggingFace API for image scanning
- [ ] Build photo upload and scanning feature
- [ ] Integrate HuggingFace API for recipe generation
- [ ] Create recipe generation interface
- [ ] Handle API errors gracefully

### Phase 3: Enhanced Features
- [ ] Add expiration date warnings and notifications
- [ ] Implement search and filter for ingredients
- [ ] Add sorting options (by date, name, expiration)
- [ ] Improve recipe generation with ingredient prioritization
- [ ] Add dashboard with statistics

### Phase 4: Polish & UX
- [ ] Improve UI/UX design
- [ ] Add loading states and progress indicators
- [ ] Optimize API calls
- [ ] Add user feedback messages
- [ ] Error handling and validation

## Security & Privacy Considerations
- Store HuggingFace API token in Streamlit secrets or environment variables
- Local SQLite database (no cloud storage for MVP)
- No user authentication required (single-user local app)
- Validate all user inputs to prevent SQL injection

## Future Enhancements
- Time-series forecasting for food consumption patterns
- Classification models for spoilage risk prediction
- Shopping list generation based on consumption patterns
- Nutrition information for recipes
- Multi-user support with authentication
- Cloud database for cross-device sync
- Mobile app version
- Barcode scanning for packaged goods
- Integration with grocery store APIs

---

## Instructions for Claude
When implementing this project:
1. Start with Phase 1 to establish core functionality
2. Use SQLite for simplicity and local storage
3. Keep HuggingFace API calls efficient (free tier has rate limits)
4. Prioritize user-friendly UI with Streamlit components
5. Handle API failures gracefully with fallback options
6. Validate all user inputs before database operations
7. Keep the codebase modular and maintainable
