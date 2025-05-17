# UI/UX Design Specifications

## Design key user interfaces: Recipe List, Recipe Detail, Recipe Upload Form, User Profile, Comment Section.

```markdown
# UI/UX Design Specifications: Recipe Sharing Platform MVP

**Document Version:** 1.0
**Date:** 2023-10-27
**Prepared For:** Frontend Developer Agent, Backend Developer Agent
**Based On:** Project Context & Requirements, System Architect Specifications

---

## 1. General Design Principles & Global Elements

These principles and elements apply across all pages unless explicitly stated otherwise.

### 1.1 Design Principles

*   **Clarity:** Information architecture and visual design should make it easy for users to understand content and navigate the platform.
*   **Consistency:** Use a consistent visual language (colors, typography, spacing, components) throughout the application.
*   **Usability:** Interfaces should be intuitive and efficient for common tasks (searching, viewing, uploading).
*   **Responsiveness:** The design must adapt gracefully to different screen sizes (desktop, tablet, mobile).
*   **Accessibility:** Design with accessibility standards in mind (contrast ratios, keyboard navigation, alt text for images).

### 1.2 Color Palette

A warm, inviting, and clean palette inspired by food and kitchens.

*   **Primary:** `#5D4037` (Dark Brown - for headings, important text)
*   **Secondary:** `#8BC34A` (Lime Green - for buttons, accents, active states)
*   **Accent:** `#FFB74D` (Orange - for highlight elements, secondary actions)
*   **Background:** `#F5F5F5` (Light Gray - overall page background)
*   **Surface:** `#FFFFFF` (White - card backgrounds, form fields)
*   **Text:** `#212121` (Dark Gray - body text, labels)
*   **Subtle Text/Lines:** `#BDBDBD` (Light Gray - borders, disabled states, subtle text)
*   **Success:** `#4CAF50` (Green)
*   **Warning:** `#FFC107` (Amber)
*   **Error:** `#F44336` (Red)

### 1.3 Typography

Clean and readable sans-serif fonts from Google Fonts for performance and compatibility.

*   **Headings (H1, H2, H3, H4):** Lato
    *   H1: 36px, Bold, `#5D4037`
    *   H2: 28px, Bold, `#5D4037`
    *   H3: 22px, Semi-Bold, `#5D4037`
    *   H4: 18px, Semi-Bold, `#212121`
*   **Body Text:** Open Sans
    *   Body Large: 16px, Regular, `#212121`
    *   Body Small: 14px, Regular, `#212121`
*   **Links/Buttons:** Open Sans, 16px, Semi-Bold (color varies based on context, see components)
*   **Labels:** Open Sans, 14px, Semi-Bold, `#5D4037`

### 1.4 Iconography

Clean, outline style icons. Use a consistent library (e.g., Material Icons, Font Awesome Free).

*   Style: Outline/Stroke
*   Color: `#5D4037` or `#8BC34A` depending on context/interactivity
*   Common icons: Search, Filter, User, Heart (outline/filled for save), Star (outline/filled for rating), Edit, Delete, Plus, Menu (hamburger), Back, Clock (prep time), Scale (servings), Comment.

### 1.5 Layout & Spacing

*   **Grid System:** Use a 12-column responsive grid for main content layout.
*   **Spacing:** Use a consistent spacing scale based on multiples of 4px or 8px. Common values: 8px, 16px, 24px, 32px, 40px, 48px.
*   **Padding:** Consistent page padding (e.g., 24px on desktop, 16px on mobile).
*   **Max Content Width:** Limit main content width on large screens for readability (e.g., 1200px).

### 1.6 Components (Reusable)

*   **Buttons:**
    *   Primary: `#8BC34A` background, White text, rounded corners (4px), padding (12px vertical, 20px horizontal). Hover: slightly darker background.
    *   Secondary: White background, `#8BC34A` border (1px), `#8BC34A` text, rounded corners (4px). Hover: `#8BC34A` background, White text.
    *   Text Button: Transparent background, `#5D4037` text. Hover: subtle underline or background highlight.
*   **Input Fields:** White background, 1px `#BDBDBD` border, 8px padding, rounded corners (4px). Focus: `#8BC34A` border. Error: `#F44336` border. Include clear labels.
*   **Cards:** White background (`#FFFFFF`), subtle shadow, rounded corners (8px), consistent internal padding. Used for recipes, comments, profile sections.
*   **Rating Stars:** Interactive stars (outline/filled) using Accent color (`#FFB74D`).
*   **Tags/Pills:** Small rounded labels for categories or dietary info. Background: `#F5F5F5`, border: `BDBDBD`, text: `#5D4037`, 4px padding vertical, 8px horizontal, rounded corners.

---

## 2. Recipe List Page

### 2.1 User Flow

1.  User lands on or navigates to the recipe list.
2.  User browses available recipes.
3.  User can search for recipes by keywords (title, ingredients).
4.  User can filter recipes (by dietary restrictions, cuisine, etc.).
5.  User clicks on a recipe card to view details.

### 2.2 Layout Principles

*   Responsive layout adapting from a multi-column grid (desktop) to a single-column list (mobile).
*   Prominent search and filter UI at the top or in a sidebar (desktop).
*   Infinite scroll or pagination for loading more recipes.

### 2.3 Mockup Description (Desktop)

*   **Header:** Site logo (left), Navigation (links: Home, Browse, Upload, Profile), Search bar (integrated or separate icon triggering overlay/expansion), User Avatar/Login button (right).
*   **Main Area:**
    *   Top section: H1 "Explore Recipes". Below, a persistent Search Input field and Filter Button/Sidebar trigger.
    *   Filter Sidebar (optional, triggered by button or persistent on desktop): Contains checkboxes/dropdowns for various filter criteria (Dietary, Cuisine, Meal Type, etc.).
    *   Recipe Grid/List: Displays recipe cards in a grid (e.g., 3-4 columns on desktop).
*   **Recipe Card (Component):**
    *   Image: Top of the card, covering width, aspect ratio ~4:3.
    *   Content Area: Below image, with internal padding.
        *   Recipe Title (H4, truncated if needed).
        *   Author (Small text, Body Small size).
        *   Rating (Star icons, count - e.g., 4.5/5).
        *   Optional quick info: Prep Time icon + value, Servings icon + value (Body Small size).
    *   Interaction: Clicking anywhere on the card navigates to Recipe Detail page. Hover state: subtle scaling or background change.

### 2.4 Interaction Design

*   **Search:** As user types, consider showing suggestions (optional MVP). Hitting Enter or clicking a search icon triggers search results refresh.
*   **Filtering:** Clicking filter options immediately updates the displayed recipe list or requires clicking an "Apply Filters" button (latter is safer for multiple selections). Clear "Reset Filters" option.
*   **Recipe Card Hover:** Visual feedback indicating the card is interactive.

### 2.5 Accessibility Considerations

*   Ensure search and filter inputs have clear labels and are keyboard navigable.
*   Use `alt` text for all recipe images in cards.
*   Maintain sufficient contrast ratios for text on card backgrounds.

---

## 3. Recipe Detail Page

### 3.1 User Flow

1.  User navigates from the Recipe List or a direct link.
2.  User views detailed information about a specific recipe.
3.  User can save the recipe to their profile (requires login).
4.  User can rate the recipe (requires login).
5.  User can read existing comments.
6.  User can add a new comment (requires login).

### 3.2 Layout Principles

*   Clear hierarchy: Large hero image or section, followed by title, metadata, and then distinct sections for description, ingredients, instructions, nutritional info, and comments.
*   Use cards or distinct background areas to visually separate sections.

### 3.3 Mockup Description (Desktop)

*   **Hero Section:**
    *   Large Recipe Image (prominent, potentially full-width or contained).
    *   Overlay or adjacent area with:
        *   Recipe Title (H1).
        *   Author link (Body Large, clickable to profile).
        *   Short Description/Tagline (Body Large).
        *   Metadata: Prep Time (icon + value), Cook Time (icon + value), Servings (icon + value).
        *   Action Buttons: "Save Recipe" (Heart icon - outline/filled based on saved status), "Rate Recipe" (Star icons), "Print" icon, "Share" icon.
*   **Main Content Area:** Arranged in distinct sections, potentially in two columns on large screens (e.g., Ingredients on the left, Instructions/Nutritional on the right) or stacked vertically.
    *   **Description:** H3 "Description", followed by Body Large text.
    *   **Ingredients:** H3 "Ingredients". Unordered list (`<ul>`) of ingredients (Body Large). Each item could potentially link to an ingredient search (future feature).
    *   **Instructions:** H3 "Instructions". Ordered list (`<ol>`) of steps (Body Large).
    *   **Nutritional Information:** H3 "Nutritional Information". Display structured data clearly (e.g., table, definition list `<dl>`, or key-value pairs). Specify values per serving. (e.g., Calories: 250, Protein: 15g, etc.).
    *   **Tags/Categories:** Display relevant tags (e.g., #vegetarian, #italian) using Tag components.

*   **Comments Section:** (See Section 6) Located below the main recipe content.

### 3.4 Interaction Design

*   **Save Recipe:** Clicking the Heart icon toggles the saved status. Requires user authentication. If not logged in, prompt login/signup.
*   **Rate Recipe:** Clicking a star icon submits a rating. Requires user authentication. Users can change their rating.
*   **Print/Share:** Standard browser/platform share actions.
*   **Comments:** Users can submit new comments and see them appear (potentially pending moderation in a later phase).

### 3.5 Accessibility Considerations

*   Ensure clear headings structure (`H1`, `H3`) for screen reader navigation.
*   Lists (ingredients, instructions) should use proper semantic markup (`<ul>`, `<ol>`).
*   Input fields in the comments section must have labels.
*   Keyboard navigation for interactive elements (buttons, rating stars).

---

## 4. Recipe Upload Form Page

### 4.1 User Flow

1.  User navigates to the "Upload Recipe" page (requires login).
2.  User fills out the form with recipe details.
3.  User uploads an image.
4.  User adds ingredients and instructions dynamically.
5.  User adds nutritional information (structured or free text).
6.  User reviews and submits the form.
7.  User sees a confirmation or error message.

### 4.2 Layout Principles

*   Form divided into logical sections (e.g., Basic Info, Ingredients, Instructions, etc.).
*   Clear labels for all input fields.
*   Visual indication of required fields.
*   Dynamic fields (Ingredients, Instructions) with clear Add/Remove buttons.

### 4.3 Mockup Description (Desktop)

*   **Header:** Standard header.
*   **Main Area:**
    *   H1 "Upload New Recipe".
    *   Form:
        *   **Basic Information Section:**
            *   Recipe Title (Text Input, Required)
            *   Short Description (Textarea)
            *   Prep Time (Number Input, Unit dropdown: mins/hours)
            *   Cook Time (Number Input, Unit dropdown: mins/hours)
            *   Servings (Number Input)
            *   Category/Cuisine (Dropdown/Select, potentially multi-select)
            *   Dietary Restrictions (Checkboxes/Tags: Vegetarian, Vegan, Gluten-Free, etc.)
        *   **Image Upload Section:**
            *   H3 "Recipe Image".
            *   File Upload Input (`<input type="file">`).
            *   Area to display preview of uploaded image.
            *   Guidelines for image format/size.
        *   **Ingredients Section:**
            *   H3 "Ingredients".
            *   List of current ingredients. Each item has a Text Input (e.g., "1 cup flour", "2 large eggs") and a "Remove" button (icon).
            *   Button: "+ Add Ingredient" below the list.
        *   **Instructions Section:**
            *   H3 "Instructions".
            *   List of current steps. Each item has a Textarea (for longer steps) and a "Remove" button (icon).
            *   Button: "+ Add Step" below the list.
        *   **Nutritional Information Section:**
            *   H3 "Nutritional Information (Optional)".
            *   Option 1 (Simpler): Single Textarea for free-form entry.
            *   Option 2 (Structured): Input fields for common values (Calories, Fat, Protein, Carbs, Fiber, Sugar). Labels: "Calories (kcal)", "Total Fat (g)", etc. Users can fill what they know.
        *   **Action Buttons:**
            *   "Save Draft" (Secondary Button - optional MVP)
            *   "Submit Recipe" (Primary Button)
            *   "Cancel" (Text Button)

### 4.4 Interaction Design

*   **Dynamic Fields:** Clicking "+ Add Ingredient" or "+ Add Step" adds a new, empty input field/textarea to the list. Clicking "Remove" deletes the corresponding field.
*   **Image Upload:** Provide visual feedback while the image is uploading and display a preview upon successful temporary upload.
*   **Form Validation:** Provide inline validation feedback for required fields and incorrect input types upon submission attempt or when fields lose focus.
*   **Submission:** Primary button triggers data validation and POST request to the backend. Show a loading state. Upon success, redirect to the new Recipe Detail page or a confirmation page. Upon error, display error messages clearly near relevant fields or at the top of the form.

### 4.5 Accessibility Considerations

*   Ensure all form inputs have associated `<label>` elements.
*   Clearly indicate required fields (e.g., with an asterisk `*` and `aria-required="true"`).
*   Provide clear error messages that are associated with the relevant form field (`aria-describedby`).
*   Ensure keyboard navigation and focus states are correct for all form elements, including dynamic Add/Remove buttons.

---

## 5. User Profile Page

### 5.1 User Flow

1.  User navigates to their profile page (requires login).
2.  User views their uploaded recipes.
3.  User views their saved recipes.
4.  User can click on recipe cards to view details.
5.  User can edit their profile (future scope, link to settings).
6.  User can log out.

### 5.2 Layout Principles

*   Clear separation between user information, uploaded recipes, and saved recipes.
*   Use cards or lists to display recipes, consistent with the Recipe List page component.
*   Information hierarchy: User info at the top, followed by recipe sections.

### 5.3 Mockup Description (Desktop)

*   **Header:** Standard header.
*   **Main Area:**
    *   H1 "My Profile".
    *   **Profile Information Section (Card):**
        *   User Avatar (Circular image, default avatar if none uploaded).
        *   Username (H2).
        *   Optional: Short Bio/Location (Body Large).
        *   Optional: "Edit Profile" button/link (Secondary Button).
        *   "Logout" button (Text Button or standalone button).
    *   **Uploaded Recipes Section (Card):**
        *   H3 "My Uploaded Recipes".
        *   Displays recipe cards uploaded by the user, similar layout to the Recipe List page (can be a smaller grid or list within the card).
        *   If no recipes, display a message like "You haven't uploaded any recipes yet." and a link to the Upload page.
    *   **Saved Recipes Section (Card):**
        *   H3 "My Saved Recipes".
        *   Displays recipe cards the user has saved (favorited). Layout consistent with Uploaded Recipes.
        *   If no saved recipes, display a message like "You haven't saved any recipes yet." and a link back to the Recipe List page.

### 5.4 Interaction Design

*   Clicking recipe cards navigates to the Recipe Detail page.
*   Clicking "Edit Profile" (if implemented) navigates to a profile settings page.
*   Clicking "Logout" logs the user out and redirects to the homepage or login page.

### 5.5 Accessibility Considerations

*   Ensure meaningful `alt` text for the user avatar image.
*   Use proper heading structure (`H1`, `H3`).
*   Ensure recipe cards within the profile are keyboard navigable.

---

## 6. Comment Section (Part of Recipe Detail Page)

### 6.1 User Flow

1.  User views existing comments on a recipe.
2.  Logged-in user writes a new comment.
3.  Logged-in user submits the comment.
4.  User sees their comment added to the list.

### 6.2 Layout Principles

*   Located at the bottom of the Recipe Detail page.
*   Input form for new comments is clearly separated from the list of existing comments.
*   Each comment in the list is presented in a clear, readable format.

### 6.3 Mockup Description (Desktop)

*   **Section Container (Card or distinct area):**
    *   H3 "Comments".
    *   **Add Comment Form:** (Displayed if user is logged in)
        *   User's Avatar (Small, circular).
        *   Textarea input field labeled "Add a comment..."
        *   Submit Button (Primary Button, e.g., "Post Comment"). Disabled if the textarea is empty.
        *   (If user is NOT logged in: Display message "Please login to leave a comment." with a link to the login page).
    *   **Comments List:**
        *   Separator line.
        *   List of existing comments (most recent first, optional sorting later).
        *   Each Comment Item:
            *   Commenter's Avatar (Small, circular).
            *   Commenter's Username (Body Small, Semi-Bold, potentially clickable to profile - future scope).
            *   Comment Timestamp (Body Small, Subtle Text color).
            *   Comment Text (Body Large).

### 6.4 Interaction Design

*   **Submit Comment:** Clicking the "Post Comment" button sends the comment text to the backend. Show a loading state. Upon success, clear the textarea and prepend the new comment to the top of the comments list. Upon error, display an error message.
*   Textarea expands slightly as the user types multiple lines.

### 6.5 Accessibility Considerations

*   Ensure the comment textarea has a proper label.
*   The "Post Comment" button should be clearly distinguishable and keyboard navigable.
*   Comments list should be structured accessibly (e.g., using list markup conceptually).

---

These specifications provide a foundation for the UI/UX design of the Recipe Sharing Platform MVP. Consistent application of the defined color palette, typography, iconography, and layout principles is crucial for a cohesive user experience. Interaction design and accessibility considerations should be upheld during frontend implementation.
```

## Design UI/UX for: Implement User Interface based on UI/UX designs and connect to Backend API endpoints for all specified features.

```markdown
# UI/UX Design Specifications: Recipe Sharing Platform MVP

**Document Version:** 1.0
**Date:** 2023-10-27
**Prepared For:** Frontend Developer Agent, Backend Developer Agent
**Based On:** Project Context & Requirements, System Architect Specifications

---

## 1. General Design Principles & Global Elements

These principles and elements apply across all pages unless explicitly stated otherwise.

### 1.1 Design Principles

*   **Clarity:** Information architecture and visual design should make it easy for users to understand content and navigate the platform.
*   **Consistency:** Use a consistent visual language (colors, typography, spacing, components) throughout the application.
*   **Usability:** Interfaces should be intuitive and efficient for common tasks (searching, viewing, uploading).
*   **Responsiveness:** The design must adapt gracefully to different screen sizes (desktop, tablet, mobile).
*   **Accessibility:** Design with accessibility standards in mind (contrast ratios, keyboard navigation, alt text for images).

### 1.2 Color Palette

A warm, inviting, and clean palette inspired by food and kitchens.

*   **Primary:** `#5D4037` (Dark Brown - for headings, important text)
*   **Secondary:** `#8BC34A` (Lime Green - for buttons, accents, active states)
*   **Accent:** `#FFB74D` (Orange - for highlight elements, secondary actions)
*   **Background:** `#F5F5F5` (Light Gray - overall page background)
*   **Surface:** `#FFFFFF` (White - card backgrounds, form fields)
*   **Text:** `#212121` (Dark Gray - body text, labels)
*   **Subtle Text/Lines:** `#BDBDBD` (Light Gray - borders, disabled states, subtle text)
*   **Success:** `#4CAF50` (Green)
*   **Warning:** `#FFC107` (Amber)
*   **Error:** `#F44336` (Red)

### 1.3 Typography

Clean and readable sans-serif fonts from Google Fonts for performance and compatibility.

*   **Headings (H1, H2, H3, H4):** Lato
    *   H1: 36px, Bold, `#5D4037`
    *   H2: 28px, Bold, `#5D4037`
    *   H3: 22px, Semi-Bold, `#5D4037`
    *   H4: 18px, Semi-Bold, `#212121`
*   **Body Text:** Open Sans
    *   Body Large: 16px, Regular, `#212121`
    *   Body Small: 14px, Regular, `#212121`
*   **Links/Buttons:** Open Sans, 16px, Semi-Bold (color varies based on context, see components)
*   **Labels:** Open Sans, 14px, Semi-Bold, `#5D4037`

### 1.4 Iconography

Clean, outline style icons. Use a consistent library (e.g., Material Icons, Font Awesome Free).

*   Style: Outline/Stroke
*   Color: `#5D4037` or `#8BC34A` depending on context/interactivity
*   Common icons: Search, Filter, User, Heart (outline/filled for save), Star (outline/filled for rating), Edit, Delete, Plus, Menu (hamburger), Back, Clock (prep time), Scale (servings), Comment.

### 1.5 Layout & Spacing

*   **Grid System:** Use a 12-column responsive grid for main content layout.
*   **Spacing:** Use a consistent spacing scale based on multiples of 4px or 8px. Common values: 8px, 16px, 24px, 32px, 40px, 48px.
*   **Padding:** Consistent page padding (e.g., 24px on desktop, 16px on mobile).
*   **Max Content Width:** Limit main content width on large screens for readability (e.g., 1200px).

### 1.6 Components (Reusable)

*   **Buttons:**
    *   Primary: `#8BC34A` background, White text, rounded corners (4px), padding (12px vertical, 20px horizontal). Hover: slightly darker background.
    *   Secondary: White background, `#8BC34A` border (1px), `#8BC34A` text, rounded corners (4px). Hover: `#8BC34A` background, White text.
    *   Text Button: Transparent background, `#5D4037` text. Hover: subtle underline or background highlight.
*   **Input Fields:** White background, 1px `#BDBDBD` border, 8px padding, rounded corners (4px). Focus: `#8BC34A` border. Error: `#F44336` border. Include clear labels.
*   **Cards:** White background (`#FFFFFF`), subtle shadow, rounded corners (8px), consistent internal padding. Used for recipes, comments, profile sections.
*   **Rating Stars:** Interactive stars (outline/filled) using Accent color (`#FFB74D`).
*   **Tags/Pills:** Small rounded labels for categories or dietary info. Background: `#F5F5F5`, border: `BDBDBD`, text: `#5D4037`, 4px padding vertical, 8px horizontal, rounded corners.

---

## 2. Recipe List Page

### 2.1 User Flow

1.  User lands on or navigates to the recipe list.
2.  User browses available recipes.
3.  User can search for recipes by keywords (title, ingredients).
4.  User can filter recipes (by dietary restrictions, cuisine, etc.).
5.  User clicks on a recipe card to view details.

### 2.2 Layout Principles

*   Responsive layout adapting from a multi-column grid (desktop) to a single-column list (mobile).
*   Prominent search and filter UI at the top or in a sidebar (desktop).
*   Infinite scroll or pagination for loading more recipes.

### 2.3 Mockup Description (Desktop)

*   **Header:** Site logo (left), Navigation (links: Home, Browse, Upload, Profile), Search bar (integrated or separate icon triggering overlay/expansion), User Avatar/Login button (right).
*   **Main Area:**
    *   Top section: H1 "Explore Recipes". Below, a persistent Search Input field and Filter Button/Sidebar trigger.
    *   Filter Sidebar (optional, triggered by button or persistent on desktop): Contains checkboxes/dropdowns for various filter criteria (Dietary, Cuisine, Meal Type, etc.).
    *   Recipe Grid/List: Displays recipe cards in a grid (e.g., 3-4 columns on desktop).
*   **Recipe Card (Component):**
    *   Image: Top of the card, covering width, aspect ratio ~4:3.
    *   Content Area: Below image, with internal padding.
        *   Recipe Title (H4, truncated if needed).
        *   Author (Small text, Body Small size).
        *   Rating (Star icons, count - e.g., 4.5/5).
        *   Optional quick info: Prep Time icon + value, Servings icon + value (Body Small size).
    *   Interaction: Clicking anywhere on the card navigates to Recipe Detail page. Hover state: subtle scaling or background change.

### 2.4 Interaction Design

*   **Search:** As user types, consider showing suggestions (optional MVP). Hitting Enter or clicking a search icon triggers search results refresh.
*   **Filtering:** Clicking filter options immediately updates the displayed recipe list or requires clicking an "Apply Filters" button (latter is safer for multiple selections). Clear "Reset Filters" option.
*   **Recipe Card Hover:** Visual feedback indicating the card is interactive.

### 2.5 Accessibility Considerations

*   Ensure search and filter inputs have clear labels and are keyboard navigable.
*   Use `alt` text for all recipe images in cards.
*   Maintain sufficient contrast ratios for text on card backgrounds.

---

## 3. Recipe Detail Page

### 3.1 User Flow

1.  User navigates from the Recipe List or a direct link.
2.  User views detailed information about a specific recipe.
3.  User can save the recipe to their profile (requires login).
4.  User can rate the recipe (requires login).
5.  User can read existing comments.
6.  User can add a new comment (requires login).

### 3.2 Layout Principles

*   Clear hierarchy: Large hero image or section, followed by title, metadata, and then distinct sections for description, ingredients, instructions, nutritional info, and comments.
*   Use cards or distinct background areas to visually separate sections.

### 3.3 Mockup Description (Desktop)

*   **Hero Section:**
    *   Large Recipe Image (prominent, potentially full-width or contained).
    *   Overlay or adjacent area with:
        *   Recipe Title (H1).
        *   Author link (Body Large, clickable to profile).
        *   Short Description/Tagline (Body Large).
        *   Metadata: Prep Time (icon + value), Cook Time (icon + value), Servings (icon + value).
        *   Action Buttons: "Save Recipe" (Heart icon - outline/filled based on saved status), "Rate Recipe" (Star icons), "Print" icon, "Share" icon.
*   **Main Content Area:** Arranged in distinct sections, potentially in two columns on large screens (e.g., Ingredients on the left, Instructions/Nutritional on the right) or stacked vertically.
    *   **Description:** H3 "Description", followed by Body Large text.
    *   **Ingredients:** H3 "Ingredients". Unordered list (`<ul>`) of ingredients (Body Large). Each item could potentially link to an ingredient search (future feature).
    *   **Instructions:** H3 "Instructions". Ordered list (`<ol>`) of steps (Body Large).
    *   **Nutritional Information:** H3 "Nutritional Information". Display structured data clearly (e.g., table, definition list `<dl>`, or key-value pairs). Specify values per serving. (e.g., Calories: 250, Protein: 15g, etc.).
    *   **Tags/Categories:** Display relevant tags (e.g., #vegetarian, #italian) using Tag components.

*   **Comments Section:** (See Section 6) Located below the main recipe content.

### 3.4 Interaction Design

*   **Save Recipe:** Clicking the Heart icon toggles the saved status. Requires user authentication. If not logged in, prompt login/signup.
*   **Rate Recipe:** Clicking a star icon submits a rating. Requires user authentication. Users can change their rating.
*   **Print/Share:** Standard browser/platform share actions.
*   **Comments:** Users can submit new comments and see them appear (potentially pending moderation in a later phase).

### 3.5 Accessibility Considerations

*   Ensure clear headings structure (`H1`, `H3`) for screen reader navigation.
*   Lists (ingredients, instructions) should use proper semantic markup (`<ul>`, `<ol>`).
*   Input fields in the comments section must have labels.
*   Keyboard navigation for interactive elements (buttons, rating stars).

---

## 4. Recipe Upload Form Page

### 4.1 User Flow

1.  User navigates to the "Upload Recipe" page (requires login).
2.  User fills out the form with recipe details.
3.  User uploads an image.
4.  User adds ingredients and instructions dynamically.
5.  User adds nutritional information (structured or free text).
6.  User reviews and submits the form.
7.  User sees a confirmation or error message.

### 4.2 Layout Principles

*   Form divided into logical sections (e.g., Basic Info, Ingredients, Instructions, etc.).
*   Clear labels for all input fields.
*   Visual indication of required fields.
*   Dynamic fields (Ingredients, Instructions) with clear Add/Remove buttons.

### 4.3 Mockup Description (Desktop)

*   **Header:** Standard header.
*   **Main Area:**
    *   H1 "Upload New Recipe".
    *   Form:
        *   **Basic Information Section:**
            *   Recipe Title (Text Input, Required)
            *   Short Description (Textarea)
            *   Prep Time (Number Input, Unit dropdown: mins/hours)
            *   Cook Time (Number Input, Unit dropdown: mins/hours)
            *   Servings (Number Input)
            *   Category/Cuisine (Dropdown/Select, potentially multi-select)
            *   Dietary Restrictions (Checkboxes/Tags: Vegetarian, Vegan, Gluten-Free, etc.)
        *   **Image Upload Section:**
            *   H3 "Recipe Image".
            *   File Upload Input (`<input type="file">`).
            *   Area to display preview of uploaded image.
            *   Guidelines for image format/size.
        *   **Ingredients Section:**
            *   H3 "Ingredients".
            *   List of current ingredients. Each item has a Text Input (e.g., "1 cup flour", "2 large eggs") and a "Remove" button (icon).
            *   Button: "+ Add Ingredient" below the list.
        *   **Instructions Section:**
            *   H3 "Instructions".
            *   List of current steps. Each item has a Textarea (for longer steps) and a "Remove" button (icon).
            *   Button: "+ Add Step" below the list.
        *   **Nutritional Information Section:**
            *   H3 "Nutritional Information (Optional)".
            *   Option 1 (Simpler): Single Textarea for free-form entry.
            *   Option 2 (Structured): Input fields for common values (Calories, Fat, Protein, Carbs, Fiber, Sugar). Labels: "Calories (kcal)", "Total Fat (g)", etc. Users can fill what they know.
        *   **Action Buttons:**
            *   "Save Draft" (Secondary Button - optional MVP)
            *   "Submit Recipe" (Primary Button)
            *   "Cancel" (Text Button)

### 4.4 Interaction Design

*   **Dynamic Fields:** Clicking "+ Add Ingredient" or "+ Add Step" adds a new, empty input field/textarea to the list. Clicking "Remove" deletes the corresponding field.
*   **Image Upload:** Provide visual feedback while the image is uploading and display a preview upon successful temporary upload.
*   **Form Validation:** Provide inline validation feedback for required fields and incorrect input types upon submission attempt or when fields lose focus.
*   **Submission:** Primary button triggers data validation and POST request to the backend. Show a loading state. Upon success, redirect to the new Recipe Detail page or a confirmation page. Upon error, display error messages clearly near relevant fields or at the top of the form.

### 4.5 Accessibility Considerations

*   Ensure all form inputs have associated `<label>` elements.
*   Clearly indicate required fields (e.g., with an asterisk `*` and `aria-required="true"`).
*   Provide clear error messages that are associated with the relevant form field (`aria-describedby`).
*   Ensure keyboard navigation and focus states are correct for all form elements, including dynamic Add/Remove buttons.

---

## 5. User Profile Page

### 5.1 User Flow

1.  User navigates to their profile page (requires login).
2.  User views their uploaded recipes.
3.  User views their saved recipes.
4.  User can click on recipe cards to view details.
5.  User can edit their profile (future scope, link to settings).
6.  User can log out.

### 5.2 Layout Principles

*   Clear separation between user information, uploaded recipes, and saved recipes.
*   Use cards or lists to display recipes, consistent with the Recipe List page component.
*   Information hierarchy: User info at the top, followed by recipe sections.

### 5.3 Mockup Description (Desktop)

*   **Header:** Standard header.
*   **Main Area:**
    *   H1 "My Profile".
    *   **Profile Information Section (Card):**
        *   User Avatar (Circular image, default avatar if none uploaded).
        *   Username (H2).
        *   Optional: Short Bio/Location (Body Large).
        *   Optional: "Edit Profile" button/link (Secondary Button).
        *   "Logout" button (Text Button or standalone button).
    *   **Uploaded Recipes Section (Card):**
        *   H3 "My Uploaded Recipes".
        *   Displays recipe cards uploaded by the user, similar layout to the Recipe List page (can be a smaller grid or list within the card).
        *   If no recipes, display a message like "You haven't uploaded any recipes yet." and a link to the Upload page.
    *   **Saved Recipes Section (Card):**
        *   H3 "My Saved Recipes".
        *   Displays recipe cards the user has saved (favorited). Layout consistent with Uploaded Recipes.
        *   If no saved recipes, display a message like "You haven't saved any recipes yet." and a link back to the Recipe List page.

### 5.4 Interaction Design

*   Clicking recipe cards navigates to the Recipe Detail page.
*   Clicking "Edit Profile" (if implemented) navigates to a profile settings page.
*   Clicking "Logout" logs the user out and redirects to the homepage or login page.

### 5.5 Accessibility Considerations

*   Ensure meaningful `alt` text for the user avatar image.
*   Use proper heading structure (`H1`, `H3`).
*   Ensure recipe cards within the profile are keyboard navigable.

---

## 6. Comment Section (Part of Recipe Detail Page)

### 6.1 User Flow

1.  User views existing comments on a recipe.
2.  Logged-in user writes a new comment.
3.  Logged-in user submits the comment.
4.  User sees their comment added to the list.

### 6.2 Layout Principles

*   Located at the bottom of the Recipe Detail page.
*   Input form for new comments is clearly separated from the list of existing comments.
*   Each comment in the list is presented in a clear, readable format.

### 6.3 Mockup Description (Desktop)

*   **Section Container (Card or distinct area):**
    *   H3 "Comments".
    *   **Add Comment Form:** (Displayed if user is logged in)
        *   User's Avatar (Small, circular).
        *   Textarea input field labeled "Add a comment..."
        *   Submit Button (Primary Button, e.g., "Post Comment"). Disabled if the textarea is empty.
        *   (If user is NOT logged in: Display message "Please login to leave a comment." with a link to the login page).
    *   **Comments List:**
        *   Separator line.
        *   List of existing comments (most recent first, optional sorting later).
        *   Each Comment Item:
            *   Commenter's Avatar (Small, circular).
            *   Commenter's Username (Body Small, Semi-Bold, potentially clickable to profile - future scope).
            *   Comment Timestamp (Body Small, Subtle Text color).
            *   Comment Text (Body Large).

### 6.4 Interaction Design

*   **Submit Comment:** Clicking the "Post Comment" button sends the comment text to the backend. Show a loading state. Upon success, clear the textarea and prepend the new comment to the top of the comments list. Upon error, display an error message.
*   Textarea expands slightly as the user types multiple lines.

### 6.5 Accessibility Considerations

*   Ensure the comment textarea has a proper label.
*   The "Post Comment" button should be clearly distinguishable and keyboard navigable.
*   Comments list should be structured accessibly (e.g., using list markup conceptually).

---

These specifications provide a foundation for the UI/UX design of the Recipe Sharing Platform MVP. Consistent application of the defined color palette, typography, iconography, and layout principles is crucial for a cohesive user experience. Interaction design and accessibility considerations should be upheld during frontend implementation.
```