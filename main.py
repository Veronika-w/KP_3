from pprint import pprint

from api import create_database
from config import config
from src.api import APIAdapter, save_data_to_database
from src.create_bd import DBManager


def main():
    countries = ["Russia", "Canada", "United States", "China"]
    api = APIAdapter()
    for country in countries:
        airplanes = api.get_airplanes_by_country(country)
        # pprint(airplanes)

    params = config()
    create_database("airplanes", params)
    save_data_to_database(airplanes, "airplanes", params)
    db = DBManager("airplanes", params)
    for country, count in db.get_countries_and_aeroplanes_count():
        print(f"Страна: {country}, Самолетов: {count}")
    list_aeroplanes = db.get_all_aeroplanes()
    print(f"Список всех воздушных судов: {list_aeroplanes}")
    avg_speed = db.get_avg_speed()
    print(f"Средняя скорость по всем самолетам: {avg_speed}")
    aeroplanes = db.get_aeroplanes_with_higher_speed()
    print(f"Самолеты, у которых скорость выше средней: {aeroplanes}")
    airplanes_callsign = db.get_aeroplanes_with_keyword("AN")
    for plane in airplanes_callsign:
        print(f"Самолеты, в позывном, которых содержится 'AN': {plane}")

if __name__ == "__main__":
    main()
