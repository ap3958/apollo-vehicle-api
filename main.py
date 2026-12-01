import sqlite3
from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import initialize_database
from pydantic import StrictStr, StrictInt, field_validator

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import request_validation_exception_handler

app = FastAPI()

@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    exc: RequestValidationError
):

    for error in exc.errors():
        if error["type"] == "json_invalid":
            return JSONResponse(
                status_code=400,
                content={"detail": "Malformed JSON request body"}
            )

    return await request_validation_exception_handler(
        request, exc
    )

initialize_database()


# Define the required vehicle information

class Vehicle(BaseModel):
    vin: StrictStr
    manufacturer_name: StrictStr
    description: StrictStr
    horse_power: StrictInt
    model_name: StrictStr
    model_year: StrictInt
    purchase_price: Decimal
    fuel_type: StrictStr

    @field_validator(
        "vin",
        "manufacturer_name",
        "description",
        "model_name",
        "fuel_type"
    )
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Field must not be empty")
        return value

    @field_validator("purchase_price", mode="before")
    @classmethod
    def validate_price(cls, value):
        if type(value) not in (int, float):
            raise ValueError(
                "Purchase price must be a JSON number"
            )
        return value

# Retrieve all vehicles
@app.get("/vehicle")
def get_vehicles():
    connection = sqlite3.connect("vehicles.db")
    connection.row_factory = sqlite3.Row
    
    try:
        cursor = connection.execute(
            "SELECT * FROM vehicles"
        )

        rows = cursor.fetchall()
        vehicles = [dict(row) for row in rows]

        return vehicles

    finally:
        connection.close()


# Create a new vehicle
@app.post("/vehicle", status_code=201)
def create_vehicle(vehicle: Vehicle):

    connection = sqlite3.connect("vehicles.db")
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.execute(
            """
            INSERT INTO vehicles (
                vin,
                manufacturer_name,
                description,
                horse_power,
                model_name,
                model_year,
                purchase_price,
                fuel_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vehicle.vin,
                vehicle.manufacturer_name,
                vehicle.description,
                vehicle.horse_power,
                vehicle.model_name,
                vehicle.model_year,
                str(vehicle.purchase_price),
                vehicle.fuel_type
            )
        )

        connection.commit()

        new_id = cursor.lastrowid

        row = connection.execute(
            "SELECT * FROM vehicles WHERE id = ?",
            (new_id,)
        ).fetchone()

        return dict(row)

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="A vehicle with this VIN already exists"
        )

    finally:
        connection.close()


@app.get("/vehicle/{vin}")
def get_vehicle(vin: str):

    connection = sqlite3.connect("vehicles.db")
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.execute(
            "SELECT * FROM vehicles WHERE vin = ?",
            (vin,)
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

        return dict(row)

    finally:
        connection.close()

@app.delete("/vehicle/{vin}", status_code=204)
def delete_vehicle(vin: str):

    connection = sqlite3.connect("vehicles.db")

    try:
        cursor = connection.execute(
            "DELETE FROM vehicles WHERE vin = ?",
            (vin,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

        connection.commit()

    finally:
        connection.close()

@app.put("/vehicle/{vin}")
def update_vehicle(vin: str, vehicle: Vehicle):

    connection = sqlite3.connect("vehicles.db")
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.execute(
            """
            UPDATE vehicles
            SET
                vin = ?,
                manufacturer_name = ?,
                description = ?,
                horse_power = ?,
                model_name = ?,
                model_year = ?,
                purchase_price = ?,
                fuel_type = ?
            WHERE vin = ?
            """,
            (
                vehicle.vin,
                vehicle.manufacturer_name,
                vehicle.description,
                vehicle.horse_power,
                vehicle.model_name,
                vehicle.model_year,
                str(vehicle.purchase_price),
                vehicle.fuel_type,
                vin
            )
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

        connection.commit()

        row = connection.execute(
            "SELECT * FROM vehicles WHERE vin = ?",
            (vehicle.vin,)
        ).fetchone()

        return dict(row)

    except sqlite3.IntegrityError as error:
        connection.rollback()

        if error.sqlite_errorname == "SQLITE_CONSTRAINT_UNIQUE":
            raise HTTPException(
                status_code=409,
                detail="A vehicle with this VIN already exists"
            )

        raise

    finally:
        connection.close()


## Old ##
# import sqlite3
# from fastapi import FastAPI
# from database import initialize_database

# app = FastAPI()

# initialize_database()

# @app.get("/vehicle")
# def get_vehicles():

#     connection = sqlite3.connect("vehicles.db")
#     connection.row_factory = sqlite3.Row

#     try:
#         cursor = connection.execute(
#             "SELECT * FROM vehicles"
#         )

#         rows = cursor.fetchall()

#         vehicles = [dict(row) for row in rows]

#         return vehicles

#     finally:
#         connection.close()
