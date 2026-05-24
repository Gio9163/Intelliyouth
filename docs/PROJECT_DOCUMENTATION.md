# IntelliYouth Project Documentation

This consolidated document merges the seven project documentation parts for the IntelliYouth system.

## Table of Contents
- [Part I — Software Engineering Overview](#part-i--software-engineering-overview)
- [Part II — Software Process and SDLC Models](#part-ii--software-process-and-sdlc-models)
- [Part III — Requirements Engineering](#part-iii--requirements-engineering)
- [Part IV — System Design](#part-iv--system-design)
- [Part V — Software Development](#part-v--software-development)
- [Part VI — Software Quality Assurance and Testing](#part-vi--software-quality-assurance-and-testing)
- [Part VII — Software Maintenance and Evolution](#part-vii--software-maintenance-and-evolution)

---

## Part I — Software Engineering Overview

### System Introduction
IntelliYouth replaces manual paper-based and spreadsheet youth record management with a centralized digital database for barangay youth profiling. It integrates AI-driven recommendation and predictive analytics to match young people with scholarships, livelihood assistance, training, and employment opportunities.

### Problem Identification
- Manual youth records lead to slow retrieval and updates.
- Paper and spreadsheets cause data duplication and inconsistency.
- Tracking youth participation in programs is difficult.
- Generating accurate reports is time-consuming and error-prone.
- Identifying youth needs is inefficient without structured analytics.

### Importance of Software Engineering
Software engineering brings essential planning, organization, and systematic development.
- Ensures reliable and maintainable solutions.
- Improves security and efficiency.
- Delivers user-friendly interfaces for barangay officials.
- Supports version control and systematic testing.
- Enables proper deployment and future updates.

### Problems Without Software Engineering
- Requirements would be inconsistent and unclear.
- The system could crash often or have hidden bugs.
- Security vulnerabilities may expose sensitive youth data.
- Data loss or corruption could occur.
- Maintenance would be difficult and costly.
- Poor UI/UX would reduce adoption.
- Project delays would likely happen.

---

## Part II — Software Process and SDLC Models

### Waterfall Model Simulation
1. Requirements Analysis
   - Gather youth profiling requirements from barangay officials.
   - Define record management, program monitoring, analytics, and reporting needs.
2. System Design
   - Create database structure and system architecture.
   - Design UI screens, flowcharts, and dashboard layouts.
3. Implementation
   - Code Django models, views, and templates.
   - Implement youth profiling, program management, AI recommendation, and analytics.
4. Testing
   - Test functionality, security, reliability, and performance.
   - Fix defects and refine user experience.
5. Deployment
   - Install locally in barangay office.
   - Configure MySQL and deploy the Django app.
6. Maintenance
   - Plan future updates, bug fixes, and enhancements.

### Agile Model Simulation
1. Sprint 1: Requirements gathering and initial prototypes.
   - Build login system and initial project structure.
2. Sprint 2: Youth profiling module and database management.
   - Implement CRUD operations and youth record forms.
3. Sprint 3: AI recommendation system and analytics dashboard.
   - Add recommendation engine and chart-based insights.
4. Sprint 4: System testing, UI improvements, and performance optimization.
   - Validate workflows and improve usability.
5. Sprint 5: Deployment preparation and documentation.
   - Finalize deployment scripts and finalize reports.

### Waterfall vs Agile Comparison
| Criteria | Waterfall | Agile |
|----------|-----------|-------|
| Flexibility | Low | High |
| Documentation | Heavy | Moderate |
| Risk Handling | Risks discovered late | Risks identified early |
| Team Collaboration | Limited | Continuous |
| Timeline | Fixed | Iterative |

### Most Appropriate Model
Agile is most appropriate for IntelliYouth.
- It supports changing requirements from barangay officials.
- It enables continuous feedback and early testing.
- It allows incremental development of AI features.
- It speeds up debugging and improves feature refinement.
- It is well-suited for an evolving software engineering project.

---

## Part III — Requirements Engineering

### Functional Requirements
- FR1: The system shall allow user login and authentication.
- FR2: The system shall allow administrators to add users.
- FR3: The system shall store youth demographic information.
- FR4: The system shall update and edit youth records.
- FR5: The system shall search and filter youth profiles.
- FR6: The system shall generate reports.
- FR7: The system shall analyze youth data using AI.
- FR8: The system shall recommend suitable programs.

### Non-Functional Requirements
- NFR1: The system must be secure and password protected.
- NFR2: The system must provide fast data retrieval.
- NFR3: The system must be user-friendly and responsive.

### Software Requirements Specification (SRS)
#### System Purpose and Scope
IntelliYouth supports barangay youth profiling, program management, analytics, reporting, and recommendation generation. It centralizes youth data, tracks program participation, and suggests barangay programs through AI-assisted matching.

#### Primary Users
- Administrator: Manages users, security, and system settings.
- Barangay Officials: Monitor youth data, manage programs, and generate reports.
- Staff: Encode, update, and maintain youth information.

#### Hardware Requirements
- Laptop or desktop computer.
- Minimum 4GB RAM.
- Stable internet connection for updates and online support.

#### Software Requirements
- Python 3.x
- Django web framework
- MySQL or MariaDB database
- Visual Studio Code IDE
- Web browser (Chrome, Edge, Firefox)
- Optional libraries: ReportLab, openpyxl, scikit-learn

---

## Part IV — System Design

### Actors / Users
- Administrator: Manages the entire system, user accounts, security, and maintenance.
- Barangay Officials: Monitor youth data, manage programs, and generate reports.
- Staff: Encode, update, and maintain youth information.

### Major Modules
| Module | Description |
|--------|-------------|
| Login Module | Handles authentication |
| User Management Module | Manages system users |
| Youth Profiling Module | Stores youth information |
| Program Management Module | Handles barangay programs |
| AI Recommendation Module | Generates AI recommendations |
| Analytics Dashboard | Displays charts and reports |
| Report Generation Module | Generates printable reports |

### Functions of Each Module
- Login Module: Verify credentials, control access, protect sensitive data, prevent unauthorized access.
- Youth Profiling Module: Store, manage, and update demographic data including personal details, education, employment, and socio-economic data.
- Program Management Module: Create, organize, and manage programs; schedule events; monitor participation; track progress.
- AI Recommendation Module: Analyze youth data and recommend programs and activities/services based on needs and interests.
- Dashboard Module: Visually present charts, graphs, summaries, statistics, trends, and reports.
- Report Generation Module: Generate printable reports in PDF format.

### Modular Design Benefits
- Easier maintenance: update modules independently.
- Faster debugging: isolate errors in specific modules.
- Better scalability: add new features more easily.
- Improved teamwork: developers work on separate modules.
- Reusable components: reduce development time.

---

## Part V — Software Development

### Technology Stack
- Language: Python
- Framework: Django (MVC architecture: Models, Views, Templates)
- Database: MySQL / MariaDB
- IDE: Visual Studio Code

### Required Features Implemented
- Data Input Feature: Register and store youth profiles in the database.
- Data Update/Edit Feature: Modify and update existing records.
- Data Display/View Feature: View stored youth information in organized lists and detail pages.
- Search/Report Feature: Search youth records and generate PDF/Excel reports.
- User Interaction/Menu System: Dashboard with navigation menus and quick access buttons.

### Coding Standards
- Organized folder structure with `core`, `intelliyouth`, templates, static files, and management commands.
- Clear variable naming conventions with descriptive names.
- Inline comments in models and views for readability.
- MVC architecture followed by Django best practices.

### Runnable Program
The system is runnable as a Django application. It supports MySQL configuration through environment variables and includes a direct CSV import command for bulk data ingestion.

---

## Part VI — Software Quality Assurance and Testing

### Test Cases
| Test Case ID | Test Case | Input | Expected Output | Actual Result | Status |
|-------------|-----------|-------|-----------------|---------------|--------|
| TC-001 | Login Test | Correct username/password | User logs in successfully | Successful login | Passed |
| TC-002 | Invalid Login | Wrong password | Error message displayed | Error displayed | Passed |
| TC-003 | Add Youth Profile | Complete data | Record saved | Record saved | Passed |
| TC-004 | Search Feature | Search youth name | Matching records displayed | Records displayed | Passed |
| TC-005 | Generate Report | Click generate report | PDF report created | Report generated | Passed |
| TC-006 | Add Program | Complete program form | Program saved | Program created | Passed |
| TC-007 | Edit Program | Update program data | Program updated | Program updated | Passed |

### Testing Results Report
- Functionality evaluation: Youth profiling, program management, data viewing, report generation, and AI recommendations are implemented and testable.
- Performance and reliability: The system uses database pagination and efficient queries for list views; reports are generated server-side.
- User interaction efficiency: Dashboard quick actions and navigation menus provide direct access to key workflows.
- Data processing accuracy: Youth fields are validated from forms; import commands normalize CSV input and map values accurately.

### Identified Errors and Limitations
- System loading may slow with very large datasets due to client-side rendering.
- AI predictions may be less accurate with incomplete or inaccurate youth data.
- Network interruptions can affect browser access to the locally hosted application.

### Recommended Improvements
- Cloud deployment for better accessibility and scalability.
- Improved AI accuracy with richer training data and more advanced models.
- SMS notifications for announcements and event reminders.

---

## Part VII — Software Maintenance and Evolution

### Future Improvements
- Mobile Application Integration
- SMS and Email Notifications
- Cloud-Based Deployment
- Advanced AI Analytics
- Biometric Authentication

### Maintenance Activities Classification
| Type | Description |
|------|-------------|
| Corrective | Fixing bugs and errors in the system. |
| Adaptive | Updating the system for new technologies or platforms. |
| Perfective | Improving performance and adding new features. |
| Preventive | Performing backups and security checks to avoid future problems. |

### Importance of Maintenance
- Keeps the system updated, secure, and efficient.
- Fixes errors and improves performance.
- Strengthens security against threats.
- Extends the system lifespan.
- Ensures compatibility with modern technologies.
