# FinSight

### Personal Finance Intelligence Platform

**Understand your money. Plan your future.**

FinSight is a personal finance management and analytics platform
that helps users track financial transactions, understand spending
patterns, manage recurring payments and make informed decisions
through data visualization and automated financial insights.

Built using Python, Django and interactive analytics.

---
## Live Demo

[Open FinSight](https://anhisgope18.pythonanywhere.com/) and select **Try Live Demo**.
Explore 110 fictional transactions, filter spending by category and review recurring bills.
No sign-up is required. The demo is read-only. Select **Exit demo** to return to sign-in.

## Application Preview

### Financial Dashboard

![Financial Dashboard](docs/screenshots/dashboard.png)

### Financial Analytics

![Financial Analytics](docs/screenshots/analytics.png)

### Automated Financial Insights

![Financial Insights](docs/screenshots/financial-insights.png)

### Transaction Management

![Transactions](docs/screenshots/transactions.png)

### Smart Transaction Entry

![Add Transaction](docs/screenshots/add-transaction.png)

### Recurring Payment Tracker

![Payment Tracker](docs/screenshots/payment-tracker.png)

<details>
<summary>View Authentication Screens</summary>

### Sign In

![Login](docs/screenshots/login.png)

### Create Account

![Signup](docs/screenshots/signup.png)

</details>

> All screenshots use fictional demonstration data.

---

## Key Features

### Financial Dashboard

- Income, expense and net savings tracking
- Dynamic savings rate calculation
- Monthly financial trends
- Category-wise expenditure distribution
- Recent transaction history
- Personalized financial summaries

### Transaction Management

- Create, update and delete transactions
- Real-time transaction preview
- Merchant search with company logos
- Automatic merchant-based category suggestions
- Separate income and expense categories
- Date, category and transaction type filtering
- CSV import and export with data validation

### Financial Analytics

- Interactive income and expense comparison
- Monthly cash flow visualization
- Expense distribution charts
- Category contribution analysis
- Merchant-level spending comparison
- Automated month-over-month spending insights
- Handling of missing financial records

### Recurring Payment Management

- One-time, monthly and yearly payments
- Upcoming and completed payment history
- Automatic recurring payment scheduling
- Payment deadline indicators
- Early payment confirmation
- Automatic expense recording
- Duplicate payment prevention

### Authentication and Data Protection

- User registration and authentication
- User-specific transaction and payment access
- Server-side form validation
- CSRF protection
- Environment-based production configuration
- Atomic database operations for payment processing

---

## Technology Stack

| Component | Technologies |
|-----------|--------------|
| Programming Language | Python 3.12 |
| Backend | Django 5.2 |
| Database | SQLite |
| Frontend | HTML5, CSS3, JavaScript |
| UI Framework | Tailwind CSS, DaisyUI |
| Frontend Interactivity | Alpine.js, HTMX |
| Data Visualization | Plotly |
| Authentication | Django Allauth |
| Data Access | Django ORM |
| Testing | Pytest, Pytest-Django, Factory Boy |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |

---

## Financial Intelligence

FinSight converts recorded financial transactions into
automatically generated observations.

### Month-over-Month Analysis

The application compares equivalent completed periods across
consecutive months to calculate spending changes.

Example using demonstration data:

| Metric | Amount |
|--------|--------|
| Previous Period Expenses | ₹3,175 |
| Current Period Expenses | ₹40,852 |
| Spending Increase | ₹37,677 |
| Percentage Increase | 1,186.68% |

### Category Contribution Analysis

The platform identifies which spending category contributed
most to the overall change in recorded expenses.

Example:

> Rent contributed ₹20,000 to the recorded spending increase,
> accounting for 53.08% of the net change.

### Automatic Transaction Categorization

FinSight uses rule-based merchant mappings to suggest
appropriate expense categories.

| Merchant | Suggested Category |
|----------|-------------------|
| Spotify | Subscriptions |
| Netflix | Subscriptions |
| Swiggy | Food |
| Flipkart | Shopping |
| Uber | Transport |
| Airtel | Recharge |
| Blinkit | Groceries |

Users can override automatic suggestions at any time.

---

## Local Installation

### Prerequisites

- Python 3.12
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Anhis-18/FinSight.git
cd FinSight
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure local development

Windows Command Prompt:

```cmd
set DEBUG=True
```

Linux or macOS:

```bash
export DEBUG=True
```

For persistent development sessions, configure a private
SECRET_KEY environment variable.

### 6. Apply database migrations

```bash
python manage.py migrate
```

The migrations automatically populate 23 default financial
categories, including eight income categories and fifteen
expense categories.

### 7. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser and create an
account.

---

## Automated Testing

The project includes 35 automated test cases covering
transaction management, payment processing, category
validation, financial analytics and CSV imports.

| Testing Module | Test Cases |
|----------------|-----------:|
| Transaction Models and Views | 11 |
| Recurring Payment Management | 8 |
| Category Validation | 5 |
| Financial Analytics | 1 |
| CSV Import Validation | 6 |
| Read-only demo access | 4 |
| Total | 35 |

Install testing dependencies:

```bash
python -m pip install pytest pytest-django factory-boy
```

Run the automated test suite:

```bash
python -m pytest -v
```

### Tested Scenarios

- Income and expense calculations
- Unauthorized transaction access
- Recurring payment generation
- Duplicate payment prevention
- Month-end and leap-year payment dates
- Category and transaction type consistency
- Financial percentage calculations
- Invalid CSV rejection
- Protection against partial CSV imports

---

## CSV Import Format

Example CSV file:

```csv
type,category,merchant,amount,time
income,Salary,,50000,2026-12-01
expense,Food,Swiggy,450,2026-12-02
expense,Subscriptions,Spotify,119,2026-12-03
expense,Transport,Uber,250,2026-12-04
```

- Merchant information is optional.
- Amounts must be positive.
- Dates must follow YYYY-MM-DD format.
- Categories must match the transaction type.
- Invalid records cause the entire import to be rejected.
- Reimporting the same file creates additional records.

---

## Project Structure

```text
FinSight/
├── expenses/
│   ├── migrations/
│   ├── templates/
│   ├── tests/
│   ├── charts.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   └── resources.py
├── monprojet/
│   ├── settings.py
│   └── urls.py
├── static/
│   ├── css/
│   ├── images/
│   └── js/
├── .github/
│   └── workflows/
├── manage.py
├── requirements.txt
├── pytest.ini
├── LICENSE
└── README.md
```

---

## Future Enhancements

- Monthly budget management
- Savings goals and progress tracking
- Spending anomaly detection
- Predictive expense forecasting
- Machine learning-based transaction categorization
- Downloadable financial reports
- Payment reminder notifications
- PostgreSQL integration

---
## Acknowledgements

FinSight builds upon an MIT-licensed open-source
finance tracking project, with substantial enhancements
in financial analytics, recurring payment management,
transaction categorization and user experience.

### Major Contributions to FinSight

- Redesigned dashboard and authentication interfaces
- Interactive transaction and payment previews
- Merchant logo integration
- Rule-based category recommendation system
- Expanded financial category management
- Recurring payment processing and payment history
- Automated financial insights and contribution analysis
- Enhanced financial visualizations
- Additional automated regression tests
- Production configuration improvements

---

## Developer

**Anhis Gope**

Computer Science and Engineering Graduate

Python Full Stack Development | Data Analytics | Data Visualization

- GitHub: [Anhis-18](https://github.com/Anhis-18)

---

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.