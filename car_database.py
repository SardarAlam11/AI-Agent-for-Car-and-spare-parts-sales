"""
Car Database – Abdul Gani Motors
Easy to extend: just add entries to CARS list
"""

from typing import Optional, List

CARS = [
    {
        "id": "corolla-2024",
        "name": "Toyota Corolla",
        "brand": "Toyota",
        "fuel": "Petrol",
        "seats": 5,
        "price_pkr": 4500000,
        "price_usd": 16000,
        "price_display": "PKR 45 Lacs / ~$16,000",
        "tagline": "Pakistan's most trusted sedan — reliable, fuel-efficient, timeless.",
        "image": "/cars/corolla.jpg",
        "specs": {
            "Engine": "1.8L 4-Cylinder",
            "Power": "140 hp",
            "Fuel Economy": "14 km/L",
            "Transmission": "Automatic / Manual",
            "Safety": "7 Airbags, ABS, EBD",
            "Infotainment": "9\" Touchscreen, Apple CarPlay",
        },
        "category": ["sedan", "family", "city"],
    },
    {
        "id": "camry-2024",
        "name": "Toyota Camry",
        "brand": "Toyota",
        "fuel": "Petrol",
        "seats": 5,
        "price_pkr": 9500000,
        "price_usd": 34000,
        "price_display": "PKR 95 Lacs / ~$34,000",
        "tagline": "Executive comfort meets driving excitement.",
        "image": "/cars/camry.jpg",
        "specs": {
            "Engine": "2.5L 4-Cylinder",
            "Power": "203 hp",
            "Fuel Economy": "12 km/L",
            "Transmission": "8-Speed Automatic",
            "Safety": "10 Airbags, Pre-Collision System",
            "Infotainment": "12.3\" Display, JBL Sound",
        },
        "category": ["sedan", "executive"],
    },
    {
        "id": "rav4-2024",
        "name": "Toyota RAV4",
        "brand": "Toyota",
        "fuel": "Petrol",
        "seats": 5,
        "price_pkr": 9800000,
        "price_usd": 35000,
        "price_display": "PKR 98 Lacs / ~$35,000",
        "tagline": "Adventure-ready SUV for the modern family.",
        "image": "/cars/rav4.jpg",
        "specs": {
            "Engine": "2.0L Turbocharged",
            "Power": "235 hp",
            "Fuel Economy": "11 km/L",
            "Transmission": "8-Speed Automatic",
            "Drive": "AWD available",
            "Safety": "8 Airbags, Toyota Safety Sense",
        },
        "category": ["suv", "family", "offroad"],
    },
    {
        "id": "fortuner-2024",
        "name": "Toyota Fortuner",
        "brand": "Toyota",
        "fuel": "Diesel",
        "seats": 7,
        "price_pkr": 12000000,
        "price_usd": 43000,
        "price_display": "PKR 1.2 Crore / ~$43,000",
        "tagline": "Commanding presence. Unbeatable off-road capability.",
        "image": "/cars/fortuner.jpg",
        "specs": {
            "Engine": "2.8L Diesel Turbo",
            "Power": "204 hp / 500 Nm torque",
            "Fuel Economy": "10 km/L",
            "Transmission": "6-Speed Automatic",
            "Drive": "4WD / 4x4",
            "Seats": "7 seats (3 rows)",
        },
        "category": ["suv", "family", "offroad", "large"],
    },
    {
        "id": "yaris-2024",
        "name": "Toyota Yaris",
        "brand": "Toyota",
        "fuel": "Petrol",
        "seats": 5,
        "price_pkr": 3200000,
        "price_usd": 11500,
        "price_display": "PKR 32 Lacs / ~$11,500",
        "tagline": "Smart, nimble, and easy on your wallet.",
        "image": "/cars/yaris.jpg",
        "specs": {
            "Engine": "1.3L 4-Cylinder",
            "Power": "97 hp",
            "Fuel Economy": "16 km/L",
            "Transmission": "CVT / Manual",
            "Safety": "6 Airbags, ABS",
            "Infotainment": "8\" Touchscreen",
        },
        "category": ["sedan", "city", "budget"],
    },
    {
        "id": "camry-hybrid",
        "name": "Toyota Camry Hybrid",
        "brand": "Toyota",
        "fuel": "Hybrid",
        "seats": 5,
        "price_pkr": 11000000,
        "price_usd": 39000,
        "price_display": "PKR 1.1 Crore / ~$39,000",
        "tagline": "Luxury with extraordinary fuel savings.",
        "image": "/cars/camry-hybrid.jpg",
        "specs": {
            "Engine": "2.5L Hybrid",
            "Power": "218 hp (combined)",
            "Fuel Economy": "18 km/L",
            "Transmission": "CVT (e-CVT)",
            "Emissions": "Ultra Low",
            "Safety": "10 Airbags, Lane Keep Assist",
        },
        "category": ["sedan", "hybrid", "executive", "eco"],
    },
    {
        "id": "lexus-es",
        "name": "Lexus ES 350",
        "brand": "Lexus",
        "fuel": "Petrol",
        "seats": 5,
        "price_pkr": 18000000,
        "price_usd": 65000,
        "price_display": "PKR 1.8 Crore / ~$65,000",
        "tagline": "Japanese luxury redefined. Every detail perfected.",
        "image": "/cars/lexus-es.jpg",
        "specs": {
            "Engine": "3.5L V6",
            "Power": "302 hp",
            "Fuel Economy": "10 km/L",
            "Transmission": "8-Speed Automatic",
            "Interior": "Semi-Aniline Leather, Mark Levinson Audio",
            "Safety": "12 Airbags, Lexus Safety System+",
        },
        "category": ["luxury", "sedan", "executive"],
    },
]


class CarDatabase:
    def __init__(self):
        self.cars = CARS

    def get_all(self) -> List[dict]:
        return self.cars

    def get_all_names(self) -> List[str]:
        return [c["name"] for c in self.cars]

    def get_by_name(self, name: str) -> Optional[dict]:
        name_lower = name.lower()
        for c in self.cars:
            if name_lower in c["name"].lower():
                return c
        return None

    def get_by_id(self, car_id: str) -> Optional[dict]:
        for c in self.cars:
            if c["id"] == car_id:
                return c
        return None

    def get_price_list(self) -> List[dict]:
        return [{"name": c["name"], "price_display": c["price_display"]} for c in self.cars]

    def search(
        self,
        budget_max: Optional[int] = None,
        fuel: Optional[str] = None,
        seats: Optional[int] = None,
    ) -> List[dict]:
        results = self.cars

        if budget_max:
            results = [c for c in results if c["price_usd"] <= budget_max]

        if fuel and fuel.lower() not in ("any", "all"):
            results = [c for c in results if c["fuel"].lower() == fuel.lower()]

        if seats:
            results = [c for c in results if c["seats"] >= seats]

        return results

    def compare(self, model_names: List[str]) -> List[dict]:
        results = []
        for name in model_names:
            car = self.get_by_name(name)
            if car:
                results.append(car)
        return results
