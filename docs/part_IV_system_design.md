# Part IV — System Design

## Actors / Users
- Administrator: Manages the entire system, user accounts, security, and maintenance.
- Barangay Officials: Monitor youth data, manage programs, and generate reports.
- Staff: Encode, update, and maintain youth information.

## Major Modules
| Module | Description |
|--------|-------------|
| Login Module | Handles authentication |
| User Management Module | Manages system users |
| Youth Profiling Module | Stores youth information |
| Program Management Module | Handles barangay programs |
| AI Recommendation Module | Generates AI recommendations |
| Analytics Dashboard | Displays charts and reports |
| Report Generation Module | Generates printable reports |

## Functions of Each Module
- Login Module: Verify credentials, control access, protect sensitive data, prevent unauthorized access.
- Youth Profiling Module: Store, manage, and update demographic data including personal details, education, employment, and socio-economic data.
- Program Management Module: Create, organize, and manage programs; schedule events; monitor participation; track progress.
- AI Recommendation Module: Analyze youth data and recommend programs and activities/services based on needs and interests.
- Dashboard Module: Visually present charts, graphs, summaries, statistics, trends, and reports.
- Report Generation Module: Generate printable reports in PDF format.

## Modular Design Benefits
- Easier maintenance: update modules independently.
- Faster debugging: isolate errors in specific modules.
- Better scalability: add new features more easily.
- Improved teamwork: developers work on separate modules.
- Reusable components: reduce development time.
