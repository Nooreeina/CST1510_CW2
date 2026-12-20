# CST1510 Data App

CST1510 Data App is a Streamlit web app where users register, log in and explore public repository data from the Python organisation on GitHub. It is made for students and developers who want to view, chart, edit and ask questions about this data in one place.

**Data:** repository information for the `python` organisation, from the GitHub API: https://api.github.com/orgs/python/repos

## Features

- Register and log in, with passwords stored as bcrypt hashes, and a change password option
- **Data** page: view all records
- **Dashboard** page: summary numbers, bar, pie and scatter charts, a histogram, filters and a CSV download
- **Manage** page: add, edit and delete rows
- **Ask AI** page: ask questions about the data (needs an API key)
- A QR code setup on the home page. It is not part of the login.

## Requirements

Python `3.14.2` and the packages in `requirements.txt`.

## Run it

```
python -m venv .venv
.venv\Scripts\activate

python -m pip install -r requirements.txt
python fetch_data.py            # get the data from the API
python load_data.py             # put it in the database
python -m streamlit run main.py    #to launch the streamlit
```

The first time, use the **Register** tab on the home page to make an account, then log in.

`load_data.py` replaces the `records` table each time it runs, so changes made on the Manage page are lost if you run it again.



## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API and saves `DATA/raw.csv` |
| `load_data.py` | copies the CSV into the SQLite database |
| `main.py` | the home page: register, log in, change password |
| `pages/` | Data, Dashboard, Manage and Ask AI pages |
| `app_model/` | the code: database, users, OTP, records, login state, AI |
| `DATA/` | `raw.csv` (the data) and the database file |
| `tests/` | automated tests |

## Test it

```
python -m pytest
```

## Limits

- The OTP functions are included but are not connected to the login yet.
- One API request returns at most 100 repositories, and the CSV is a snapshot of the data at the time you run `fetch_data.py`.



