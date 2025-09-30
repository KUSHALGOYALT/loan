# Land & Loan Approval System - Simple Architecture

## 🏗️ System Overview

```
┌──────────────┐
│   Frontend   │  (React/Mobile/Postman)
└──────┬───────┘
       │ HTTP/REST
       ▼
┌──────────────┐
│    Django    │  (API + Business Logic)
│     DRF      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  PostgreSQL  │  (Database + Files)
└──────────────┘
```

## 📦 Core Components

### 1. API Layer (Django DRF)
```
/api/projects/                    → Create/list projects, upload GeoJSON
/api/projects/{id}/blocks/        → View blocks for a project
/api/rulebucket/{id}/evaluate/    → Check if rules pass
/api/loan-requests/{id}/approve/  → Approve/reject loan
```

### 2. Business Logic (Services)
```
GeoJSONParser    → Read GeoJSON file → Create blocks
ChecklistService → Store department checklist items
RuleEvaluator    → Check if rules pass (JSON)
ApprovalService  → Approve loan if all departments pass
```

### 3. Database (PostgreSQL)
```
Project  →  Block  →  Ownership  →  Owner
   ↓
ChecklistItem  ←  Department  →  RuleBucket (JSON rules)
   ↓
LoanRequest
```

## 🔄 How It Works

### Upload GeoJSON & Create Blocks
```
1. User uploads GeoJSON file
2. System parses GeoJSON FeatureCollection
3. System creates blocks with geometry for each Feature
4. Done ✓
```

### Approve Loan Request
```
1. User clicks "Approve Loan"
2. System checks all departments:
   - Load department rules (JSON)
   - Load checklist values
   - Evaluate: does checklist match rules?
3. If all pass → Approved ✓
   If any fail → Rejected ✗
```

## 📊 Database Schema (Simple)

```
Project
  ├─ Block (many blocks per project)
  │   └─ Ownership (block can have multiple owners)
  │       └─ Owner
  │
  ├─ ChecklistItem (per department)
  │   └─ Department
  │       └─ RuleBucket (rules in JSON)
  │
  ├─ PaymentPlan
  └─ LoanRequest
```

## 🎯 Rule Example

**RuleBucket JSON:**
```json
{
  "all": [
    {"key": "land_clearance", "equals": true},
    {"key": "credit_score", "gte": 700}
  ]
}
```

**Checklist Values:**
```json
{
  "land_clearance": true,
  "credit_score": 750
}
```

**Result:** ✅ Pass (all conditions met)

## 🚀 Tech Stack

- **Backend:** Django 5.2 + Django REST Framework
- **Database:** PostgreSQL (JSONB for rules & geometry)
- **Language:** Python 3.12
- **API Style:** RESTful

## 📁 Project Structure

```
last/
├── manage.py
├── core/                  # Django project settings
│   ├── settings.py
│   └── urls.py
├── approvals/             # Main app
│   ├── models.py         # Database models
│   ├── serializers.py    # API serializers
│   ├── views.py          # API endpoints
│   ├── services.py       # Business logic
│   └── urls.py           # URL routes
└── requirements.txt
```

---

**That's it!** Simple, modular, and ready to extend.
