# gudlift-registration


## Why

This is a proof of concept (POC) project to show a light-weight version of our competition booking platform. The aim is the keep things as light as possible, and use feedback from the users to iterate.  
This repository also includes a complete testing setup to validate the application behavior and performance.


## Key Features

- Booking system with points validation  
- JSON persistence  
- Multi-environment testing (unit/integration/browser/load)  
- Code style enforced using Ruff (PEP 8 compliance) 


## Getting Started

This project uses the following technologies:

- Python v3.x+

- [Flask](https://flask.palletsprojects.com/en/1.1.x/)

    Whereas Django does a lot of things for us out of the box, Flask allows us to add only what we need. 
    

- [UV](https://pypi.org/project/uv/)

    This manages project dependencies and virtual environments, ensuring that the correct packages are installed without affecting the global Python environment.  
    For more information about UV see [here](https://docs.astral.sh/uv/).

    Before you begin, please ensure you have this installed globally. 


## Installation

- After cloning, change into the directory and type:
```bash
uv venv
```
This will then set up a a virtual Python environment within that directory.

- Next, activate your virtual environment:  

For Mac or Linux:
```bash
source .venv/bin/activate
```

For Windows:
```bash
.venv\Scripts\activate
```
You should see that your command prompt has changed to the name of the folder. This means that you can install packages in here without affecting files outside. To deactivate :
```bash
deactivate
```

- Rather than hunting around for the packages you need, you can install them with:
```bash
uv sync
```
This will install all the dependencies required to run the application. If you install a newer package, make sure others know by updating the project dependencies :
```bash
uv add <package>
```

If you need to generate a requirements.txt file for compatibility purposes:
```bash
uv pip freeze > requirements.txt
```

- Flask requires that you set an environmental variable to the python file. However you do that, you'll want to set the file to be `server.py`. Check [here](https://flask.palletsprojects.com/en/1.1.x/quickstart/#a-minimal-application) for more details.
You can set it with:
```bash
FLASK_APP=server.py
```

- You should now be ready to test the application. In the working directory: 
```bash
flask run # or python -m flask run
```

- If you have any trouble setting the environement variable and running the app you may have to run both at the same time:
```bash
FLASK_APP=server.py flask run
```

The app should respond with an address you should be able to go to using your browser.


## Configuration

The application behavior can be changed using environment variables.

- `FLASK_APP`: Flask application entry point (default: `server.py`)
- `APP_ENV`: application environment:
  - default: normal application mode
  - `locust`: enables performance testing mode

Example:

```bash
FLASK_APP=server.py APP_ENV=locust flask run
```

## Current Setup

The app is powered by [JSON files](https://www.tutorialspoint.com/json/json_quick_guide.htm). This is to get around having a DB until we actually need one. The main ones are:
    
- competitions.json - list of competitions
- clubs.json - list of clubs with relevant information. You can look here to see what email addresses the app will accept for login.
- bookings.json - Lists the number of places booked for a given club and competition, with timestamps. Created once a booking is made by a club.


## Testing

- The project includes several types of tests:
    - **Unit tests** : test isolated business logic ;
    - **Integration tests** : test interaction between Flask routes and services ;
    - **Functional tests** : simulate user flows from basic interactions to end-to-end scenarios ;
    - **Performance tests** : evaluate performance under normal and stress conditions.

- Testing relies on the following tools:
    - Unit and integration tests : [pytest](https://docs.pytest.org/en/stable/), with [pytest-mock](https://pytest-mock.readthedocs.io/en/latest/usage.html)
    - Functional tests : [Selenium](https://selenium-python-api-docs.readthedocs.io/en/latest/) (Firefox driver)
    - Performance : [locust](https://docs.locust.io/en/stable/installation.html)
    - Coverage: [pytest-cov](https://pytest-cov.readthedocs.io/) (based on [coverage.py](https://coverage.readthedocs.io/))

### Run Tests

- Install testing dependencies:
```bash
uv sync --group test
```

- If you add a new testing dependency, add it to the test group with:
```bash
uv add --group test <package>
```

- Run all tests (excluding performance tests): 
```bash
pytest
```

- Use verbose mode for more detailed output:
```bash
pytest -v 
```

### Unit and integration tests

Unit tests are located in `/tests/unit_tests`, where each file corresponds to a module.

Integration tests are located in `/tests/integration_tests`, where each file corresponds to a major functionality.

Run all unit tests: 
```bash
pytest tests/unit_tests/
```

Run all integration tests:
```bash
pytest tests/integration_tests/
```

Run a single file: 
```bash
pytest tests/<folder_name>/<module_name>.py
```

Run a single test: 
```bash
pytest tests/<folder_name>/<module_name>.py::test_<function_name>
```

### Functional tests

Functional tests are located in `/tests/functional_tests`.

The same execution patterns as unit and integration tests can be used:
```bash
pytest tests/functional_tests/
pytest tests/functional_tests/<module_name>.py
pytest tests/functional_tests/<module_name>.py::test_<function_name>
```

By default, functional tests use the Firefox WebDriver. You can use a different browser by installing the corresponding [WebDriver](https://selenium-python-api-docs.readthedocs.io/en/latest/) and updating the `browser` fixture in `tests/conftest.py`.  
The live server uses the port `http://127.0.0.1:5001`, you can also switch it by updating the `live_server` fixture in `tests/conftest.py`.

### Performance tests

Performance tests are located in `/tests/performance_tests`.

Before running performance tests, stop any running Flask server and start the application with the correct environment:
```bash
APP_ENV=locust flask run
```

If you have trouble setting the environment variable :
```bash
FLASK_APP=server.py APP_ENV=locust flask run
```

While the Flask server is running, open another terminal and start the Locust server:
```bash
locust
```

if you have issue finding the file :
```bash
locust -f tests/performance_tests/locustfile.py
```


The Locust web interface will be available at `http://localhost:8089/`. 
By default, Locust will use `http://127.0.0.1:5000` as host, a spawn rate of 1 and 6 users. These values can be customized in `locust.conf`

Different weights are defined by default for the various test scenarios (endpoints, user flows, and stress tests).
You can customize them by changing the corresponding constants in `tests/performance_tests/locustfile.py`. Setting a test weight to 0 will disable the associated test.

⚠️ Performance tests persist generated data (`clubs.json`, `competitions.json`, and `bookings.json`) in `tests/performance_tests/data/`.
This data is kept after the test run to allow further analysis, but the folder must be cleaned before running another performance test.

### Coverage

To run a basic coverage report:
```bash
pytest --cov=.  
```

To generate an HTML coverage report:
```bash
pytest --cov=. --cov-report html  
```

The generated HTML report will be available at `htmlcov/index.html`.

Lines of code related to the Locust environment have been deliberately excluded from the coverage report.


## Naming convention

### Code Style

This project follows a [Ruff](https://docs.astral.sh/ruff/) configuration with:
- PEP 8 compliance (max line length: 88)
- Import sorting (Isort)
- Common bug detection (flake8-bugbear)
- Modern Python syntax (pyupgrade)
- Naming conventions (pep8-naming)
- Pyflakes checks

### Project conventions

- Flask routes : `lower_snake_case`
- JSON files :
    - Filenames: `lower_snake_case.json`
    - Keys: `lower_snake_case`
    - Values: strings only



