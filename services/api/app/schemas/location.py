from pydantic import BaseModel, Field

# Schema base con campi comuni
class LocationBase(BaseModel):
    name: str | None = Field(None, description="Name of the location")
    latitude: float = Field(..., description="Latitude of the location")
    longitude: float = Field(..., description="Longitude of the location")
    country: str | None = Field(None, description="Country of the location")

# Schema per creare una location (senza id)
class LocationCreate(LocationBase):
    pass

# Schema per aggiornare una location (tutti i campi opzionali)
class LocationUpdate(BaseModel):
    name: str | None = Field(None, description="Name of the location")
    latitude: float | None = Field(None, description="Latitude of the location")
    longitude: float | None = Field(None, description="Longitude of the location")
    country: str | None = Field(None, description="Country of the location")

# Schema per risposta API (con id)
class LocationResponse(LocationBase):
    id: int = Field(..., description="Unique identifier for the location")

    model_config = {"from_attributes": True}  # Permette conversione da SQLAlchemy model
