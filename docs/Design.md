# System Design

## Actors
- Administrator: Manages users, programs, analytics, and system settings.
- Barangay Officials: Reviews youth profiles, approves applications, and signs off on programs.
- Staff: Supports data entry, youth profiling, and recommendation review.

## Modules
1. Login Module
   - Handles authentication, sessions, and access control.
   - Uses Django auth to secure pages.
2. User Management Module
   - Creates and manages user accounts.
   - Supports staff and barangay official profiles.
3. Youth Profiling Module
   - Stores youth demographic, education, occupation, and family information.
   - Supports registration, editing, deletion, and search.
4. Program Management Module
   - Stores program details, eligibility, benefits, and scheduling.
   - Supports program creation, editing, listing, and signoff.
5. AI Recommendation Module
   - Generates program recommendations using ML or rule-based scoring.
   - Supports match reasoning and visibility control.
6. Analytics Dashboard
   - Displays youth demographics, program metrics, and AI performance.
   - Supports trend analysis and community insights.
7. Report Generation Module
   - Exports data to PDF and Excel.
   - Produces recommendation, youth, and system reports.

## Module Functions
- Login: `core/views.py` functions `user_login`, `user_logout`
- User Management: `add_user`, `user_list`, `UserRegistrationForm`
- Youth Profiling: `YouthProfile`, `add_youth`, `edit_youth`, `view_youth`, `search_youth`
- Programs: `Program`, `ProgramForm`, `add_program`, `edit_program`, `view_program`
- AI: `RecommendationService`, `IntelliYouthAI`, `generate_recommendations`, `ai_dashboard`
- Analytics: `analytics_dashboard`, `community_trends`, `system_status`
- Reports: `export_recommendations_pdf`, `export_recommendations_excel`, `export_youth_pdf`, `export_youth_excel`

## Benefits of Modular Design
- Easier to maintain each module independently
- Better separation of concerns between models, views, and templates
- Reuse of components like recommendation service in multiple views
- Scalability: new features can be added without large code changes
- Better testing: each component can be validated separately
