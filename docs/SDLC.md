# SDLC Models and Project Plan

## Waterfall Model Simulation
- Requirements: Gathered youth profiling, program recommendation, analytics, reporting, and security needs.
- Design: Documented models, modules, UI flows, and database schema.
- Implementation: Developed Django models, views, templates, and AI recommendation services.
- Testing: Created test cases for login, invalid login, youth creation, search, and recommendations.
- Deployment: Prepared MySQL-backed Django configuration, report generation, and production-ready code.
- Maintenance: Added documentation, future improvement plans, and modular code structure.

## Agile Model Simulation

### Sprint 1: Requirements Gathering and Login System
- Defined user roles: Administrator, Barangay Officials, Staff
- Built login/logout authentication and session management
- Created initial dashboard and navigation
- Defined project modules and structure

### Sprint 2: Youth Profiling and Database Management
- Implemented `YouthProfile` model and form
- Added CRUD views and templates for youth registration and profile editing
- Added search, filter, and pagination for youth profiles
- Stored demographic and socio-economic data

### Sprint 3: AI Recommendation System and Analytics Dashboard
- Implemented `RecommendationService` for program suggestions
- Added program and individual recommendation models
- Built analytics views for youth trends and AI insights
- Added AI dashboard and community trends pages

### Sprint 4: Testing, UI Improvements, and Performance Optimization
- Added test cases covering login, profile creation, search, and recommendation generation
- Improved error handling and messaging in views
- Added export features for PDF/Excel reports
- Refactored view structure and added user management support

### Sprint 5: Deployment Preparation and Documentation Completion
- Created documentation files for SRS, SDLC, design, testing, and maintenance
- Added project audit notes and future evolution plan
- Prepared code comments and module-level documentation
- Ensured system components follow Django MVC architecture

## Comparison: Waterfall vs Agile

| Criteria | Waterfall | Agile |
|---|---|---|
| Flexibility | Low; changes are expensive after design | High; supports incremental changes and feedback
| Documentation | Heavy up-front documentation | Documentation evolves with each sprint
| Risk Handling | Higher risk due to late testing | Lower risk through frequent testing and iteration
| Team Collaboration | Sequential handoffs | Continuous collaboration with iterative delivery
| Timeline | Linear, fixed phases | Iterative with frequent releases

## Justification for Agile
Agile is more appropriate because the system requires frequent stakeholder feedback, UI refinements, and evolving AI/recommendation logic. The project benefits from continuous testing, quick adaptation to new program rules, and incremental deployment of features.
