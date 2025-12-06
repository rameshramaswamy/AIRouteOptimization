# File: services/geo-engine/src/adapters/database/orm.py

from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func, Index
from sqlalchemy.orm import declarative_base, relationship
from geoalchemy2 import Geometry

Base = declarative_base()

class TruckORM(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String, unique=True, nullable=False)
    status = Column(String, default="IDLE")  # IDLE, EN_ROUTE, MAINTENANCE
    
    # Spatial Column: Point(Longitude, Latitude) using WGS84 (SRID 4326)
    location = Column(Geometry("POINT", srid=4326), nullable=True)
    
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Establish relationship (optional, for future expansion)
    # driver = relationship("DriverORM", back_populates="truck", uselist=False)

class OrderORM(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    weight_kg = Column(Float, nullable=False)
    
    # Origin and Destination as Spatial Points
    origin_location = Column(Geometry("POINT", srid=4326), nullable=False)
    destination_location = Column(Geometry("POINT", srid=4326), nullable=False)
    
    status = Column(String, default="PENDING") # PENDING, ASSIGNED, DELIVERED
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Spatial Indexes are crucial for performance ("Find trucks within 50km")
# GeoAlchemy2 automatically creates GiST indexes for Geometry columns, 
# but we ensure the naming convention matches our needs.