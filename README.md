# DepGuard

### An AI-Powered Software Dependency Analysis and Failure Prediction System

DepGuard is a web-based software dependency analysis system designed to help developers understand dependency-related issues in Maven projects and investigate the risk of dependency updates.

It analyses Maven `pom.xml` files, extracts dependency information, identifies potential dependency issues and uses machine learning to estimate the risk associated with dependency updates.

## Project Objectives

- Extract direct and supported transitive dependencies from Maven projects.
- Analyse dependency versions and identify outdated dependencies.
- Detect basic dependency issues and version conflicts.
- Investigate historical dependency-update outcomes.
- Develop a machine learning classification model to estimate dependency-update failure risk.
- Present dependency analysis and risk information through a web dashboard.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Styling | Tailwind CSS |
| Backend | Python FastAPI |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas |
| Database | MySQL |
| Charts | Recharts |
| Build and Dependency Resolution | Apache Maven |
| Version Comparison | Maven ComparableVersion |
| Version Control | Git and GitHub |

## Current Implementation Status

### Backend
- FastAPI application initialized.
- MySQL connection configured using SQLAlchemy.
- Database models and initial analysis APIs created.
- Maven `pom.xml` upload endpoint implemented.
- Basic direct dependency extraction implemented.
- Six initial automated parser tests passed.

### Machine Learning
- Historical dependency-update dataset investigated and prepared.
- Initial classification experiments conducted.
- Repository-grouped evaluation performed.
- Feature, threshold and dependency-identity experiments completed.
- Model limitations and evaluation results documented.

### Frontend
- React dashboard development and backend integration are pending.

## Dataset Research

The project investigates two research resources:

1. **Jayasuriya et al. (2025) replication package:** Primary candidate for historical dependency-update outcome analysis.
2. **BUMP:** Supplementary benchmark containing reproducible breaking dependency updates.

Dataset labels, preprocessing and evaluation are treated carefully. Recorded update failures are not automatically assumed to be caused by dependency changes.

## Project Structure

```text
DepGuard/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   └── services/
│   ├── uploads/
│   ├── requirements.txt
│   └── .env
│
├── dataset/
│   └── processed/
│
├── ml/
│
├── scripts/
│
├── tools/
│   └── maven-version-checker/
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following software:

- Python
- Java JDK
- Apache Maven
- MySQL Server
- Node.js and npm
- Git

### Backend Setup

Clone the repository:

```powershell
git clone https://github.com/adarsh-kv/DepGuard.git
cd DepGuard
```

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
python -m pip install -r backend\requirements.txt
```

### Database Configuration

Create a MySQL database named:

```sql
CREATE DATABASE depguard_db;
```

Create the `backend/.env` file with your local database credentials:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=depguard_db
DB_USER=root
DB_PASSWORD=your_mysql_password
```

Do not commit `.env` or expose database credentials.

### Run the Backend

From the project root:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend URL:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## Testing

Run the initial Maven parser tests:

```powershell
python scripts\test_pom_parser.py
```

The initial test suite checks multiple dependencies, property-based versions, missing versions, empty dependency sections, invalid XML and unsupported XML roots.

## Project Scope

The initial implementation focuses exclusively on Maven projects using `pom.xml` files.

Support for Node.js and Python dependency configuration files is outside the current project scope.

## Project Status

DepGuard is under active development. Features are implemented and verified incrementally. Machine learning results are experimental and do not yet establish reliable prediction of dependency-caused failures.

## Repository

[GitHub – DepGuard](https://github.com/adarsh-kv/DepGuard)

---

**Project:** DepGuard  
**Full Title:** An AI-Powered Software Dependency Analysis and Failure Prediction System