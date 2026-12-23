# Shark Tracker

![CI](https://github.com/RushBri/sharktracker/actions/workflows/ci.yml/badge.svg)

A Django app that shows tagged sharks on a map and alerts you when one is detected near a beach you're watching. This is my second Python project.

**The sharks are simulated for now.** I'm waiting to hear back from OCEARCH about using their real data.

**This is not a safety system.** Shark tags only report when the shark surfaces, so the data is delayed. An alert means a shark was detected near there recently, not that it's there now. Don't use this to decide if it's safe to swim.

## What it does

- Shows each shark's latest position on a map
- Shows a shark's details and the path it has taken
- Lets you sign up and add beaches to watch, with a radius
- Creates an alert when a shark is detected inside that radius
- Emails the alert (for now it just prints in the terminal)
- Fetches new data every 5 minutes

## Built with

Python, Django, SQLite, Leaflet, Django-Q2, pytest and GitHub Actions

## Running it

```bash
git clone https://github.com/RushBri/sharktracker.git
cd sharktracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_schedule
python manage.py runserver
```

In a second terminal, start the worker so it fetches on a schedule:

```bash
source .venv/bin/activate
python manage.py qcluster
```

To fetch once by hand, run `python manage.py fetch_pings`.

## Tests

```bash
pytest
```

## How some of it works

- The data source is separate from the rest of the app, so I can swap the simulator for real data later.
- The same ping can't be saved twice, and the same ping can't alert the same watched area twice.
- Distance is calculated with the haversine formula in plain Python.
- The app waits at least 4 minutes between fetches, so it won't hammer a real data source.