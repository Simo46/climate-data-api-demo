from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
from datetime import datetime
from sqlalchemy import func

from app.database import get_db
from app.models.measurement import Measurement
from app.schemas.measurement import MeasurementCreate, MeasurementResponse, MeasurementUpdate

router = APIRouter(
    prefix="/measurements",
    tags=["measurements"]
)

@router.get("/", response_model=List[MeasurementResponse])
def get_measurements(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all measurements with pagination"""
    measurements = db.query(Measurement).offset(skip).limit(limit).all()
    return measurements

@router.get("/stats")
def get_statistics(
    location_id: int | None = None,
    measurement_type: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db)
):
    """Get statistics for measurements (avg, min, max, count)"""
    query = db.query(
        Measurement.measurement_type,
        func.avg(Measurement.value).label('avg'),
        func.min(Measurement.value).label('min'),
        func.max(Measurement.value).label('max'),
        func.count(Measurement.id).label('count')
    )

    if location_id:
        query = query.filter(Measurement.location_id == location_id)
    if measurement_type:
        query = query.filter(Measurement.measurement_type == measurement_type)
    if start_date:
        query = query.filter(Measurement.timestamp >= start_date)
    if end_date:
        query = query.filter(Measurement.timestamp <= end_date)

    stats = query.group_by(Measurement.measurement_type).order_by(Measurement.measurement_type).all()

    return {
        "statistics": [
            {
                "type": s.measurement_type,
                "average": float(s.avg) if s.avg else None,
                "min": float(s.min) if s.min else None,
                "max": float(s.max) if s.max else None,
                "count": s.count
            }
            for s in stats
        ]
    }

@router.get("/{measurement_id}", response_model=MeasurementResponse)
def get_measurement(measurement_id: int, db: Session = Depends(get_db)):
    """Get a specific measurement by ID"""
    measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if measurement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Measurement with id {measurement_id} not found"
        )
    return measurement

@router.post("/", response_model=MeasurementResponse, status_code=status.HTTP_201_CREATED)
def create_measurement(measurement: MeasurementCreate, db: Session = Depends(get_db)):  
    """Create a new measurement"""
    db_measurement = Measurement(**measurement.model_dump())
    db.add(db_measurement)
    db.commit()
    db.refresh(db_measurement)
    return db_measurement

@router.put("/{measurement_id}", response_model=MeasurementResponse)
def update_measurement(
    measurement_id: int,
    measurement_update: MeasurementUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing measurement"""
    db_measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if db_measurement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Measurement with id {measurement_id} not found"
        )

    # Update only provided fields
    update_data = measurement_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_measurement, key, value)

    db.commit()
    db.refresh(db_measurement)
    return db_measurement

@router.delete("/{measurement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_measurement(measurement_id: int, db: Session = Depends(get_db)):
    """Delete a measurement"""
    db_measurement = db.query(Measurement).filter(Measurement.id == measurement_id).first()
    if db_measurement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Measurement with id {measurement_id} not found"
        )
    db.delete(db_measurement)
    db.commit()
    return

@router.post("/upload/", status_code=status.HTTP_201_CREATED)
def upload_measurement(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a measurement file (CSV with columns: location_id, measurement_type, value, unit, timestamp)"""
    df = pd.read_csv(file.file)

    required_columns = ["location_id", "measurement_type", "value", "unit", "timestamp"]
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required columns: {', '.join(missing_columns)}"
        )

    measurements_created = 0
    try:
        for _, row in df.iterrows():
            measurement = Measurement(
                location_id=int(row["location_id"]), 
                measurement_type=row["measurement_type"],
                value=float(row["value"]),
                unit=row["unit"],
                timestamp=pd.to_datetime(row["timestamp"])
            )
            db.add(measurement)
            measurements_created += 1
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing file: {str(e)}"
        )
    
    return {
        "filename": file.filename,
        "measurements_created": measurements_created
    }