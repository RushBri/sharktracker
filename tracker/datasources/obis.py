import requests
import logging

logger = logging.getLogger(__name__)

URL = "https://api.obis.org/v3/occurrence"

def clean_sighting(record):
    return {
        "id": record["id"],
        "latitude": record["decimalLatitude"],
        "longitude": record["decimalLongitude"],
        "date": record.get("eventDate", "")[:10],
        "dataset": record.get("datasetName", "Unknown dataset"),
        "license": record.get("license", "Check dataset page"),
        "credit": record.get("rightsHolder", "Unknown"),
    }

def fetch_sightings():
    params = {
        "scientificname": "Carcharodon carcharias",
        "geometry": "POLYGON((-76 38,-69 38,-69 42,-76 42,-76 38))",
        "size": 100,
    }
    try:
        response = requests.get(URL, params=params, timeout=10)
        response.raise_for_status()
        return [clean_sighting(record) for record in response.json()["results"]]
    except (requests.RequestException, KeyError) as error:
        logger.warning("Could not get OBIS sightings: %s", error)
        return []