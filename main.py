from src.api import APIAdapter, save_data_to_database
from src.create_bd import DBManager
from pprint import pprint
from config import config
from api import create_database


def main():
    countries = ["Russia", "Canada", "United States", "China"]
    api = APIAdapter()
    for country in countries:
        airplanes = api.get_airplanes_by_country(country)
        pprint(airplanes)

    params = config()
    create_database('airplanes', params)
    save_data_to_database(airplanes, 'airplanes', params)

if __name__ == "__main__":
    main()