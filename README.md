# Shark Tracker

![CI](https://github.com/RushBri/sharktracker/actions/workflows/ci.yml/badge.svg)

A Django app that maps tagged-shark positions and creates an alert when one is detected near a beach you're watching.

**Live demo:** https://sharktracker-j8f4.onrender.com (free hosting, so the first load may take about a minute)

> **This is not a safety system.** The tracked sharks and alerts are **simulated**. Real tag pings are delayed, so even with real data an alert would mean "detected near here recently," not "a shark is there now."
![Map showing simulated sharks and historical sightings](docs/map.png)

I asked OCEARCH for permission to use their tracking data and they declined. The map also shows a small set of historical white shark sightings from OBIS, credited to their sources.

## Features

- Map of each shark's latest position
- Shark pages with details and the path taken
- Sign up and watch beaches with a custom radius
- Alert history when a shark is detected inside a watched radius
- Simulated sharks updated on an hourly schedule

## How it works

GitHub Actions runs `fetch_pings` hourly. It gets pings from a data source, saves the new ones to Postgres (Neon) and creates alerts. The Django app on Render reads that database and draws the map with Leaflet.

## Design decisions

- **Swappable data source:** the simulator follows a shared interface, so another tracking source can be added without rewriting the alert logic.
- **No duplicates:** a shark can't have two pings for the same time, and the same ping can't alert the same watched area twice.
- **Haversine before PostGIS:** distance math in plain Python is simple and easy to test. PostGIS would suit a much larger number of pings and areas.
- **Polite fetching:** fetches are at least 4 minutes apart, and OBIS results are cached for 24 hours.
- **GitHub Actions as the scheduler:** it keeps hosting free, but runs can be delayed.

## Limitations

- The live site does not send alert emails.
- Each simulator run moves a shark 3 hours of travel, so simulated speeds don't match the clock.
- GitHub can pause the schedule after 60 days without repository activity.

## Built with

Python, Django, Postgres (SQLite locally), Leaflet, pytest, GitHub Actions, Render, Gunicorn and WhiteNoise

## Running it locally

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

To fetch on a local schedule (Django-Q2), run this in a second terminal:

```bash
source .venv/bin/activate
python manage.py qcluster
```

To fetch once by hand, run `python manage.py fetch_pings`. Locally, alert emails print in the terminal.

## Tests

```bash
pytest
```