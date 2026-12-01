# Vehicle CRUD API

A small REST API built with **Python, FastAPI, and SQLite**. It stores vehicle records and provides endpoints to create, retrieve, update, and delete them. Vehicle identification numbers (VINs) must be unique regardless of letter case.

## Requirements

- Python 3
- A Unix-like command line (such as macOS Terminal)

## Setup

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Initialize the SQLite database (optional; the application also initializes it when loaded):

```bash
python database.py
```

Start the development server:

```bash
fastapi dev main.py
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

## Vehicle fields

| Field | Data type |
| --- | --- |
| `vin` | string (case-insensitively unique) |
| `manufacturer_name` | string |
| `description` | string |
| `horse_power` | integer |
| `model_name` | string |
| `model_year` | integer |
| `purchase_price` | decimal |
| `fuel_type` | string |

SQLite assigns each created vehicle a unique integer `id` included in the response.

### Example vehicle request body

```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Used sedan",
  "horse_power": 160,
  "model_name": "Accord",
  "model_year": 2003,
  "purchase_price": 12500.50,
  "fuel_type": "Gasoline"
}
```

## Endpoints

| Method | Path | Purpose | Success status |
| --- | --- | --- | --- |
| GET | `/vehicle` | List all vehicles | 200 |
| POST | `/vehicle` | Add a vehicle | 201 |
| GET | `/vehicle/{vin}` | Retrieve a vehicle by VIN | 200 |
| PUT | `/vehicle/{vin}` | Replace an existing vehicle's fields | 200 |
| DELETE | `/vehicle/{vin}` | Delete a vehicle by VIN | 204 |

The PUT request requires the complete vehicle body. The URL VIN identifies the existing record. Successful DELETE requests have no response body.

The API returns JSON error responses, including 400 for malformed JSON, 422 for invalid vehicle data, 404 for vehicles that do not exist, and 409 for conflicting VINs.

## Command-line examples

List vehicles:

```bash
curl http://127.0.0.1:8000/vehicle
```

Create a vehicle:

```bash
curl -i -X POST http://127.0.0.1:8000/vehicle \
  -H 'Content-Type: application/json' \
  -d '{"vin":"1HGCM82633A004352","manufacturer_name":"Honda","description":"Used sedan","horse_power":160,"model_name":"Accord","model_year":2003,"purchase_price":12500.50,"fuel_type":"Gasoline"}'
```

Retrieve the newly created vehicle:

```bash
curl http://127.0.0.1:8000/vehicle/1HGCM82633A004352
```

## Automated tests

The project includes pytest tests for the five endpoints and representative error conditions. Tests use temporary SQLite databases, so your local `vehicles.db` does not need to be populated.

Run from the project directory:

```bash
python -m pytest -v
```

You do **not** need to run the FastAPI development server to execute the tests.

## Project structure

```text
apollo-vehicle-api/
├── main.py           # FastAPI application and endpoints
├── database.py       # SQLite schema and initialization
├── test_main.py      # Automated tests
├── requirements.txt  # Python packages
├── .gitignore        # Local files excluded from Git
└── README.md         # Setup and usage instructions
```

The local SQLite database file (`vehicles.db`) and virtual environment (`.venv`) are created locally and excluded from Git.
