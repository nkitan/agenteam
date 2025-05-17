# System Architecture

Here is the MVP system design for the Recipe Sharing Platform:

**1. Technology Stack Recommendations:**

*   **Backend:** Python/Django (Robust framework with excellent ORM for scalable data modeling, built-in admin, and security features)
*   **Database:** PostgreSQL (Scalable RDBMS, strong support for structured and semi-structured data like JSON for nutritional info)
*   **Frontend:** React (Popular, component-based library for building interactive user interfaces)
*   **Search/Filtering:** PostgreSQL Full-Text Search and Database Indexing (Sufficient for initial MVP performance on medium scale)

**2. Data Flow Description:**

*   **Recipe Upload Flow:** User interacts with Frontend form -> Frontend sends POST request with recipe data to Backend API -> Backend validates data, processes image uploads, saves recipe details (ingredients, instructions, nutritional info, etc.) to PostgreSQL DB -> Backend responds with success/failure -> Frontend shows confirmation.
*   **Recipe Search/Filter Flow:** User enters search terms/selects filters on Frontend -> Frontend sends GET request with query/filter parameters to Backend API -> Backend queries PostgreSQL DB using indexing and full-text search capabilities -> Backend serializes results -> Frontend receives and displays recipe list.

**3. Project Structure:**

```
/recipe-sharing-platform
├── /backend
│   ├── /recipes         # Recipe app (models, views, urls, serializers)
│   ├── /users           # User/Auth app (models, views, urls)
│   ├── /comments        # Comment app
│   ├── /core            # Core settings, utils
│   ├── manage.py
│   └── requirements.txt
├── /frontend
│   ├── /public
│   ├── /src
│   │   ├── /components      # Reusable UI components
│   │   ├── /pages           # Page-level components (Home, RecipeList, RecipeDetail, Profile, RecipeForm)
│   │   ├── /api             # API interaction logic
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
└── README.md
```

**4. Dependencies on Other Agents:**

@UI_UX_Designer - Design key user interfaces: Recipe List, Recipe Detail, Recipe Upload Form, User Profile, Comment Section. [NEEDS SA_Design_Output]
@Backend_Developer - Implement REST API for User Management (Auth, Profile), Recipe CRUD, Recipe Search & Filtering, Recipe Rating, Commenting, and Saving Favorites. Define database schema based on design. [NEEDS SA_Design_Output]
@Frontend_Developer - Implement User Interface based on UI/UX designs and connect to Backend API endpoints for all specified features. [NEEDS SA_Design_Output, UI_UX_Designer_Output, Backend_Developer_API_Endpoints]