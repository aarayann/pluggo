from decimal import Decimal
from sqlalchemy import select

from app.db import SessionLocal
from app.models import ChargingPoint, Connector, Station

STATIONS = [
    ("Sector 62 Hub", "Block A, Sector 62", "Noida"),
    ("Knowledge Park Plaza", "Knowledge Park II", "Greater Noida"),
    ("Cyber City Charge", "DLF Cyber City", "Gurugram"),
]

POINTS = [
    ("P1", Connector.CCS2, Decimal("60.00")),
    ("P2", Connector.CCS2, Decimal("30.00")),
    ("P3", Connector.TYPE2, Decimal("22.00")),
]



def main():
    with SessionLocal() as db:
        for name, address, city in STATIONS:
            station = db.scalar(
                select(Station).where(Station.name == name)
            )

            if station is None:
                station = Station(
                    name=name, address=address, city=city
                )
                db.add(station)
                db.flush()

            for code, connector, power in POINTS:
                point = db.scalar(
                    select(ChargingPoint).where(
                        ChargingPoint.station_id == station.id,
                        ChargingPoint.code == code
                    )
                )

                if point is None:
                    db.add(ChargingPoint(
                        station_id=station.id,
                        code=code,
                        connector_type=connector,
                        power_kw=power
                    ))

        db.commit()

    print("Seeded stations and points.")


if __name__ == "__main__":
    main()



