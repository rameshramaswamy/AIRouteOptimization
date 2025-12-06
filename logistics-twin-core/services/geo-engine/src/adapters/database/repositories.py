from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from geoalchemy2 import WKTElement
from src.adapters.database.orm import TruckORM
from src.domain.schemas import TruckCreate, Location

class TruckRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_truck(self, truck: TruckCreate) -> TruckORM:
        point_wkt = f"POINT({truck.location.longitude} {truck.location.latitude})"
        
        db_truck = TruckORM(
            license_plate=truck.license_plate,
            location=WKTElement(point_wkt, srid=4326)
        )
        self.db.add(db_truck)
        await self.db.commit()
        await self.db.refresh(db_truck)
        return db_truck

    async def get_trucks_within_range(self, location: Location, radius_km: float):
        point_wkt = f"POINT({location.longitude} {location.latitude})"
        radius_meters = radius_km * 1000

        # Async Select Statement
        stmt = select(TruckORM).where(
            func.ST_DWithin(
                TruckORM.location.cast(type_=func.geography(4326)),
                func.ST_GeogFromText(point_wkt),
                radius_meters
            )
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()