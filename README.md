

# RemedyTrack

RemedyTrack is a web application designed to help organizations manage cybersecurity findings and track their remediation progress. During security assessments, organizations may identify numerous vulnerabilities or areas that need improvement. Keeping track of these findings, especially when multiple people are responsible for addressing them, can become difficult.

RemedyTrack provides a central location for documenting findings, assigning remediation responsibilities, and tracking the status of identified issues. Users can record findings, categorize them by severity, and update their progress as corrective actions are completed.

The goal is to provide IT staff and security personnel with a simple way to stay organized and ensure that identified security issues are not overlooked or left unresolved.

## Installation

### Prerequisites

- Python 3.11 or newer
- Git
- pip

### Setup

1. Clone the repository:

```bash
git clone https://github.com/chandlercrist/remedy-track.git
cd remedy-track
```

2. Create a virtual environment:

```bash
python3 -m venv .venv
```

3. Activate the virtual environment (macOS/Linux):

```bash
source .venv/bin/activate
```

4. Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

5. Generate a local secret key:

```bash
python -c "from pathlib import Path; from django.core.management.utils import get_random_secret_key; Path('.secret_key').write_text(get_random_secret_key())"
```

6. Set up the database:

```bash
python manage.py migrate
```

7. Create an administrator account:

```bash
python manage.py createsuperuser
```

## Getting Started

Start the Django development server:

```bash
python manage.py runserver
```

Once the server is running, open a browser and navigate to:

http://127.0.0.1:8000/

The application is designed to allow users to:

- View and manage cybersecurity findings.
- Record new findings and assign severity levels.
- Assign responsibility for remediation tasks.
- Update findings as remediation work progresses.
- Review outstanding findings.

To access the Django administrative interface, navigate to:

http://127.0.0.1:8000/admin/

To stop the development server, press `Ctrl+C` in the terminal.



## Deployment

RemedyTrack is hosted on PythonAnywhere and can be accessed at:

https://chanc.pythonanywhere.com

The hosted application uses HTTPS and a separate SQLite database containing sample findings. Demonstration accounts are available for security analyst and IT staff users. Login credentials are provided separately.

## Testing

Automated tests can be executed locally using:

```bash
python manage.py test --verbosity=2
```

GitHub Actions also runs the automated tests when changes are pushed to the repository or a pull request is opened.

### Test Results

| Test Case | Expected Result | Actual Result |
|---|---|---|
| Valid login | User is authenticated | Passed |
| Invalid login | Authentication is denied | Passed |
| Create finding | Finding is saved | Passed |
| Change assignment | New assignment is saved | Passed |
| Update assigned finding | Status is updated without changing restricted fields | Passed |
| Unauthorized modification | Request is denied | Passed |
| Unauthorized creation | Request is denied | Passed |
| Filter findings | Matching findings are returned | Passed |
| Dashboard | Status counts are accurate | Passed |
| Unauthenticated access | User is redirected to login | Passed |
| Invalid input | Invalid data is rejected | Passed |
| Script escaping | Script content is rendered as text | Passed |
| Missing CSRF token | Request is denied | Passed |

All 13 automated tests passed locally.

## Limitations

RemedyTrack is a minimum viable product designed for basic cybersecurity finding and remediation tracking. The hosted application uses SQLite and is intended for demonstration and testing rather than production use.


## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.


