from typing import Any

import psycopg2
import requests

from src.abstract_classes import AbstractAPIAdapter


class APIAdapter(AbstractAPIAdapter):
    """
    Класс для работы с 'https://nominatim.openstreetmap.org/search'
    и 'https://opensky-network.org/api/states/all?'
    """

    def __init__(self):
        self.__openstreetmap_url = "https://nominatim.openstreetmap.org/search"
        self.__opensky_url = "https://opensky-network.org/api/states/all?"

    def _connect(self, url: str, params: dict = None, headers: dict = None):
        """Метод проверяющий доступность API"""
        try:
            response = requests.get(url=url, params=params, headers=headers)
            if response.status_code != 200:
                raise Exception(f"API error: {response.status_code}")
            return response
        except Exception as e:
            raise e

    def get_coordinates(self, country: str) -> list:
        headers = {
            "User-Agent": "test-app/1.0",
        }

        params = {
            "country": country,
            "format": "json",
            "limit": 1,
        }

        response = requests.get(
            url=self.__openstreetmap_url,
            params=params,
            headers=headers,
        )

        data = response.json()
        if not data:
            raise ValueError(f"Не найдена информация по стране: {country}")

        geo_coordinates = data[0].get("boundingbox")

        return geo_coordinates

    def get_airplanes_in_area(self, area_geo_coordinates: list) -> dict:
        # Параметры для фильтрации самолетов по их географическим координатам.
        params = {
            "lamin": area_geo_coordinates[0],
            "lamax": area_geo_coordinates[1],
            "lomin": area_geo_coordinates[2],
            "lomax": area_geo_coordinates[3],
        }

        response = requests.get(url=self.__opensky_url, params=params)

        return response.json()

    def get_data(self) -> list:
        if self.aeroplanes is None:
            raise ValueError("Сначала нужно получить самолеты по стране.")
        data = self.aeroplanes.get("states", [])
        list_airplanes = []

        for air in data:
            list_airplanes.append(
                {
                    "callsign": air[1].strip(),
                    "country": air[2],
                    "velocity": air[9],
                    "vertical_rate": air[11],
                    "geo_altitude": air[13],
                }
            )

        return list_airplanes

    def get_airplanes_by_country(self, country: str) -> list:
        get_coordinates = self.get_coordinates(country)
        self.aeroplanes = self.get_airplanes_in_area(get_coordinates)
        return self.get_data()


# if __name__ == "__main__":
#     api = APIAdapter()
#     api.get_airplanes_by_country("Canada")
#     airplanes = api.get_data()
#     print(airplanes)


def create_database(database_name: str, params: dict):
    """Создание базы данных и таблиц для сохранения данных о странах и самолетах."""

    conn = psycopg2.connect(dbname="postgres", **params)
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"DROP DATABASE {database_name}")
    cur.execute(f"CREATE DATABASE {database_name}")

    cur.close()
    conn.close()

    conn = psycopg2.connect(dbname=database_name, **params)

    with conn.cursor() as cur:
        cur.execute("""
                    CREATE TABLE countries (
                    country_id SERIAL PRIMARY KEY,
                    country VARCHAR(50))
                    """)

    with conn.cursor() as cur:
        cur.execute("""
                    CREATE TABLE aeroplanes (
                    aeroplane_id SERIAL PRIMARY KEY,
                    callsign VARCHAR(10),
                    country_id INT REFERENCES countries(country_id),
                    velocity REAL,
                    geo_altitude REAL,
                    vertical_rate REAL)
                    """)

    conn.commit()
    conn.close()


def save_data_to_database(data: list[dict[str, Any]], database_name: str, params: dict):
    """Сохранение данных о странах и самолетах в базу данных."""

    conn = psycopg2.connect(dbname=database_name, **params)
    with conn.cursor() as cur:
        for airplane in data:
            country = airplane["country"]
            cur.execute(
                "SELECT country_id FROM countries WHERE country = %s", (country,)
            )
            row = cur.fetchone()
            if row:
                country_id = row[0]
            else:
                cur.execute(
                    "INSERT INTO countries (country) VALUES (%s) RETURNING country_id",
                    (country,),
                )
                country_id = cur.fetchone()[0]
            cur.execute(
                """
                INSERT INTO aeroplanes (callsign, country_id, velocity, geo_altitude, vertical_rate)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    airplane["callsign"],
                    country_id,
                    airplane["velocity"],
                    airplane["geo_altitude"],
                    airplane["vertical_rate"],
                ),
            )
    conn.commit()
    conn.close()
