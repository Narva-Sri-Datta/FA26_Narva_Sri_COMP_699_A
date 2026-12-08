# Local Service Connect

**Student:** Narva Sri Datta  
**Course:** COMP 699 – Graduate Professional Seminar, Software Development Track  
**Semester:** Fall 2026  
**Last development update:** December 8, 2026  
**Repository:** [Local Service Connect](https://github.com/Narva-Sri-Datta/FA26_Narva_Sri_COMP_699_A)

## 1. Project Overview

Local Service Connect is a web application that helps local users find suitable service providers for household and equipment problems. Users can describe a problem in simple English without knowing which type of service they need. The application uses Natural Language Processing (NLP) and Machine Learning (ML) to suggest a service category.

Users can review the suggested category, change it if needed, and send a request to a suitable provider. Service providers can manage incoming requests and update their progress. Administrators manage accounts, provider approvals, service categories and system records.

## 2. Project Objectives

- Simplify the process of finding local household services.
- Predict service categories from natural language problem descriptions.
- Match customers with approved and available service providers.
- Support the complete service request process from submission to feedback.
- Maintain service history and prediction records for future evaluation.
- Provide separate workspaces for customers, providers and administrators.

## 3. Main Features

### Local Users

- Register, log in, log out and update profile information.
- Create service requests with problem descriptions, equipment details and service area.
- Select a category manually or receive an ML-based suggestion.
- Review and confirm the category before saving the request.
- View matching providers, availability, categories and ratings.
- Send requests, track status and cancel eligible requests.
- Select another provider after rejection.
- View completed service history and submit ratings and feedback.

### Service Providers

- Register a provider account and manage business information.
- Select service categories and update availability.
- Receive requests sent by customers after administrator approval.
- View problem descriptions and request details.
- Accept or reject incoming requests.
- Update service status and enter completion notes.
- View completed services and customer feedback.

### Administrators

- Access the administrator workspace using authorized credentials.
- Activate or deactivate user accounts.
- Approve or deactivate provider approvals.
- Add, rename, activate, deactivate and remove service categories.
- Monitor service requests and remove invalid records manually.
- View basic reports on users, providers, categories and service requests.

### NLP and Machine Learning

- Convert problem descriptions into numerical features using TF-IDF.
- Predict service categories using Logistic Regression.
- Display the suggested category and model probability score.
- Use the confirmed category to find suitable providers.
- Store the predicted category, final category and score for later evaluation.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming and machine learning |
| Flask | Web application, routing and session management |
| Jinja2 | Dynamic HTML templates |
| HTML5 and CSS3 | Forms, dashboards and responsive page design |
| SQLite | Relational database for application records |
| scikit-learn | Text vectorization and classification |
| TF-IDF | Convert text into numerical features |
| Logistic Regression | Service category prediction |
| Werkzeug | Password hashing and verification |
| python-dotenv | Local environment configuration |
| Pytest | Automated application testing |
| Git and GitHub | Version control and development tracking |
| VS Code | Development environment |

Flask was selected because it supports a small modular web application without requiring a large framework. SQLite is suitable for the current local application because its records have clear relationships and it does not require a separate database server. TF-IDF and Logistic Regression provide a simple classification baseline that can run on a normal computer without a GPU or paid external API.

## 5. System Architecture

The application follows a modular architecture. Flask route modules handle user actions, the database module manages stored records, and the ML and matching modules handle category prediction and provider selection.

```mermaid
flowchart TD
    U[Local user / Provider / Administrator] --> UI[HTML and CSS interface]
    UI --> F[Flask route modules]
    F --> S[Authentication and authorization]
    F --> ML[TF-IDF and Logistic Regression]
    F --> M[Provider matching]
    F --> DB[SQLite database]
    M --> DB
    ML --> F
    F --> UI
```

## 6. Project Structure

```text
Local_Service_Connect_Final/
├── README.md
├── .gitignore
├── docs/
│   └── design/
│       ├── FR_TRACEABILITY.md
│       ├── MIGRATION_NOTES.md
│       └── FINAL_IMPROVEMENTS.md
├── src/
│   ├── run.py
│   ├── config.py
│   ├── seed_admin.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── sample_training_data.csv
│   ├── app/
│   │   ├── __init__.py
│   │   ├── db.py
│   │   ├── security.py
│   │   ├── ml.py
│   │   ├── matching.py
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── requests.py
│   │   │   ├── provider.py
│   │   │   ├── admin.py
│   │   │   └── reports.py
│   │   ├── templates/
│   │   └── static/css/style.css
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_smoke.py
│   │   └── test_workflow.py
│   └── instance/                 # Created at runtime
├── week2_original/
└── week3_original/
```

The current application runs from `src/`. Earlier source snapshots are retained for reference and are not required to run the current version.

## 7. Installation and Setup

### Prerequisites

- Python 3.10 or later (3.11 or 3.12 recommended)
- Git, if cloning the repository
- A web browser
- PowerShell or another terminal

### Step 1: Open the project

Clone the repository or extract the source ZIP and open the project folder in VS Code.

```powershell
git clone https://github.com/Narva-Sri-Datta/FA26_Narva_Sri_COMP_699_A.git
cd FA26_Narva_Sri_COMP_699_A
cd src
```

If using the ZIP, open its project root and run `cd src` instead.

### Step 2: Create a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure the application

The application can run locally with its default settings. For a persistent session secret, create a local `.env` file inside `src/` and set `FLASK_SECRET_KEY` to a private random value. Generate one with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

| Environment variable | Purpose / default |
|---|---|
| `FLASK_SECRET_KEY` | Private session secret; random value generated at startup if omitted |
| `SERVICE_REQUEST_DB` | Database path; defaults to `src/instance/local_service_connect.db` |
| `ADMIN_EMAIL` | Administrator email; defaults to `admin@localservice.test` |
| `ADMIN_PASSWORD` | Password used when creating the administrator; minimum eight characters |
| `COOKIE_SECURE` | Set to `1` for HTTPS deployment; default `0` for local HTTP |

Do not commit the `.env` file or real credentials. When using an existing database, set its absolute path before running the seed script or application.

### Step 5: Create an administrator

```powershell
$env:ADMIN_PASSWORD = Read-Host "Choose an administrator password"
python seed_admin.py
Remove-Item Env:ADMIN_PASSWORD
```

Default administrator email: `admin@localservice.test`. Use the password entered during setup. If the account already exists, the script does not reset its password.

### Step 6: Run the application

```powershell
python run.py
```

Open **http://127.0.0.1:5000** in your browser. Press `Ctrl+C` in the terminal to stop the application.

## 8. Database Design

| Table | Purpose |
|---|---|
| `users` | Customer, provider and administrator accounts |
| `providers` | Business information, approval and availability |
| `categories` | Service category records |
| `provider_categories` | Links providers to their service categories |
| `service_requests` | Descriptions, category predictions, assignments and statuses |
| `feedback` | Ratings and written feedback for completed requests |
| `app_metadata` | Tracks initial category setup |

The application creates missing tables automatically. The current database initialization retains existing tables and records. Back up the existing SQLite database before updating the application and verify the update on a copy first. No existing customer database is included in the final source ZIP.

## 9. NLP/ML Method

The training data is stored in `src/sample_training_data.csv`. It contains 30 example descriptions covering six trained categories: Plumbing, Electrical, Appliance Repair, Carpentry, Painting and Cleaning. The database also includes Other as a manual category.

The classifier in `src/app/ml.py` loads the CSV and trains when the Flask application starts. TF-IDF uses single words and two-word combinations, removes English stop words and applies sublinear term frequency. Logistic Regression uses balanced class weights and a maximum of 1,000 iterations.

```text
Problem description
    -> TF-IDF vectorization
    -> Logistic Regression prediction
    -> Suggested category and probability score
    -> Customer confirmation or correction
    -> Provider matching
    -> Store predicted and final categories
```

| Example input | Expected category (illustrative) |
|---|---|
| Sink pipe is leaking | Plumbing |
| Lights keep flickering | Electrical |
| Refrigerator is not cooling | Appliance Repair |
| Door hinge is broken | Carpentry |
| Bedroom wall needs painting | Painting |
| Kitchen cleaning service needed | Cleaning |

These examples are included in the training data and are not independent accuracy tests. The probability score is not a guarantee that the prediction is correct. Newly added or renamed categories require updated training data before the model can predict them directly.

## 10. End-to-End Workflow Demonstration

Use fictional test accounts and the following sample values to demonstrate the application.

1. Register a provider with business name `Pipe Repair`, service area `Nashua`, category `Plumbing` and availability `Available`.
2. Log in as administrator and approve the provider.
3. Register and log in as a local customer.
4. Create a request using description `sink pipe is leaking`, equipment `Kitchen sink` and service area `Nashua`.
5. Leave the category blank to request a prediction. Review the suggestion and confirm Plumbing.
6. Select Pipe Repair from the matching providers and send the request.
7. Log in as the provider, accept the request and update it to In Progress.
8. Complete the request with notes such as `Replaced leaking pipe`.
9. Log in as the customer and submit a rating of 5 with feedback `Good work`.
10. Check the completed service history and administrator reports.

The normal request status flow is:

```text
Submitted -> Sent to Provider -> Accepted -> In Progress -> Completed
                  |
                  +-> Rejected -> Sent to Provider (reassignment)
```

Eligible requests can also be cancelled before work begins. The current implementation permits completion directly from Accepted when completion notes are supplied.

## 11. Important Application Routes

The application uses server-rendered HTML pages and form submissions rather than a separate public REST API.

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Home page |
| GET / POST | `/register` | Account registration |
| GET / POST | `/login` | Login |
| POST | `/logout` | Logout |
| GET / POST | `/profile` | Customer profile |
| GET | `/dashboard` | Customer requests |
| GET / POST | `/requests/new` | Request creation and confirmation |
| GET | `/requests/<request_id>` | Request details |
| POST | `/requests/<request_id>/send/<provider_id>` | Send request |
| POST | `/requests/<request_id>/cancel` | Cancel request |
| POST | `/requests/<request_id>/feedback` | Submit feedback |
| GET / POST | `/providers/profile` | Provider profile |
| GET | `/provider/requests` | Provider requests |
| POST | `/provider/requests/<request_id>/decision` | Accept or reject |
| POST | `/provider/requests/<request_id>/status` | Update service status |
| GET | `/history` | Customer history |
| GET | `/provider/history` | Provider history |
| GET | `/admin` | Administrator management |
| GET | `/admin/reports` | System reports |

## 12. Functional Requirement Coverage

| Requirements | Functionality | Implementation status |
|---|---|---|
| FR-01–FR-03 | Customer accounts and profile | Implemented; verification pending |
| FR-04–FR-10 | Request creation and category confirmation | Implemented; verification pending |
| FR-11–FR-18 | Matching, request tracking, history and feedback | Implemented; verification pending |
| FR-19–FR-23 | Provider accounts, categories and availability | Implemented; verification pending |
| FR-24–FR-31 | Assigned requests, decisions, completion and history | Implemented; verification pending |
| FR-32–FR-36 | Administrator access and management | Implemented; verification pending |
| FR-37 | Invalid, duplicate and inappropriate records | Partial; manual removal available |
| FR-38 | System reporting | Basic reports implemented |
| FR-39–FR-42 | Classification, matching and prediction records | Implemented; model evaluation pending |

FR-24 is implemented through requests explicitly sent to a matching provider rather than a public job board. See `docs/design/FR_TRACEABILITY.md` and `docs/design/FINAL_IMPROVEMENTS.md` for more details. Feature implementation does not mean that all 42 requirements have passed acceptance testing.

## 13. Testing

From an activated virtual environment inside `src/`, run:

```powershell
python -m pytest -v
```

| Test file | Coverage |
|---|---|
| `src/tests/conftest.py` | Temporary test database and Flask test client |
| `src/tests/test_smoke.py` | Home, registration, login and protected administrator page |
| `src/tests/test_workflow.py` | Registration, approval, request confirmation, rejection, reassignment, completion, feedback, invalid input and CSRF protection |

The current suite defines six tests, including a complete service lifecycle test. Python syntax compilation was reported successful for the December 8 build. Runtime test results and browser verification have not yet been confirmed. The tests use a temporary database rather than the live application database.

## 14. Latest Source Code Improvements – December 8, 2026

| File path | Improvement |
|---|---|
| `src/app/__init__.py` | Form security, security headers and invalid-input handling |
| `src/config.py` | Environment configuration and session secret management |
| `src/app/db.py` | Preserve category changes across restarts |
| `src/app/routes/auth.py` | Registration validation and database transactions |
| `src/app/routes/requests.py` | Category confirmation and rejected request reassignment |
| `src/app/routes/provider.py` | Provider approval checks, decisions and completion notes |
| `src/app/matching.py` | Active category filtering and provider category information |
| `src/app/routes/admin.py` | Category renaming and duplicate-name validation |
| `src/app/templates/confirm_request.html` | New category confirmation page |
| `src/app/templates/base.html` | Navigation and secure form fields |
| `src/app/templates/index.html` | Role-based navigation |
| `src/app/templates/request_detail.html` | Request management and provider details |
| `src/app/templates/admin.html` | Category management controls |
| `src/app/static/css/style.css` | Responsive layout, forms, cards and keyboard focus |
| `src/seed_admin.py` | Database initialization and administrator setup |
| `src/tests/test_workflow.py` | Integration and security test cases |
| `docs/design/FINAL_IMPROVEMENTS.md` | Implementation changes and verification notes |

## 15. Development Milestones and Documentation

The repository should retain the original assignment submissions alongside the current source code.

| Milestone | Documentation path |
|---|---|
| Week 1 – Implementation Foundation | `docs/step_2/week_1/implementation_foundation.pdf` |
| Week 2 – Core Functionality | `docs/step_2/week_2/core_functionality.pdf` |
| Week 3 – Integration and Preliminary Evidence | `docs/step_2/week_3/integration_and_progress.pdf` |
| Step 3 – Weekly Progress | `docs/step_3/progress_report.pdf` |
| Final implementation changes | `docs/design/FINAL_IMPROVEMENTS.md` |

The milestone PDFs are existing assignment deliverables to preserve in the repository; they are not included in the latest source ZIP.

## 16. Security and Data Protection

The application includes password hashing, session-based authentication, role-based access, CSRF protection, parameterized SQL queries and basic security headers. Administrator approval is required before a provider receives customer requests. These controls support local development but do not establish production security. Use HTTPS, private environment variables and additional security testing before public deployment. Do not upload database files, passwords, API keys or private customer information to GitHub.

## 17. Current Limitations and Remaining Work

- Expand the small training dataset with varied and independently labelled problem descriptions.
- Evaluate model accuracy, precision, recall, F1-score and confusion matrix using separate test data.
- Run the automated tests and manually verify all functional requirements.
- Check responsive layouts and accessibility in actual browsers.
- Improve record moderation and reporting where needed.
- Prepare final demonstration evidence, project report and presentation.

## 18. Troubleshooting

| Problem | Solution |
|---|---|
| `requirements.txt` not found | Run the installation command inside `src/`. |
| `ModuleNotFoundError` | Activate the virtual environment and install dependencies. |
| `Set ADMIN_PASSWORD before running this script` | Set the environment variable before running `seed_admin.py`. |
| No matching providers | Check provider approval, active account, availability, category and service area. |
| Existing records not visible | Check `SERVICE_REQUEST_DB` and confirm the correct database path. |
| Invalid request after restart | Refresh the page and log in again if the session secret changed. |

## 19. Research Reference

Schlör, D., Pfister, J., & Hotho, A. (2023). Optimizing medical service request processes through language modeling and semantic search. In *2023 the 7th International Conference on Medical and Health Informatics (ICMHI)*. Association for Computing Machinery. https://doi.org/10.1145/3608298.3608324

This paper supports the idea of converting natural language service requests into structured service information. Local Service Connect applies a related idea to household services using TF-IDF and Logistic Regression rather than the paper's fine-tuned language models and semantic search method.

## 20. Project Author

Narva Sri Datta  
Graduate Professional Seminar – Software Development Track  
COMP 699 | Fall 2026

Local Service Connect is an academic software development project.
