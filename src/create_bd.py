from typing import Any, List, Tuple

import psycopg2


class DBManager:
    """Класс, который будет подключаться к БД PostgreSQL"""

    def __init__(self, database_name: str, params: dict):
        self.database_name = database_name
        self.params = params

    def _get_connection(self):
        return psycopg2.connect(dbname=self.database_name, **self.params)

    def get_countries_and_aeroplanes_count(self) -> List[Tuple[Any, ...]]:
        """Возвращает список всех стран и количество самолетов в их воздушных пространствах."""
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT c.country, COUNT(a.aeroplane_id) AS aeroplanes_count
                        FROM countries c
                        LEFT JOIN aeroplanes a ON c.country_id = a.country_id
                        GROUP BY c.country
                        ORDER BY aeroplanes_count DESC, c.country;
                    """)
            result = cur.fetchall()
        conn.close()
        return result

    def get_all_aeroplanes(self) -> List[Tuple[Any, ...]]:
        """Возвращает список всех воздушных судов."""
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT * FROM aeroplanes
                        """)
            list_aeroplanes = cur.fetchall()
        conn.close()
        return list_aeroplanes

    def get_avg_speed(self) -> float:
        """Возвращает среднюю скорость по самолетам."""
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT AVG(velocity) FROM aeroplanes;")
            avg_speed = cur.fetchone()
        conn.close()
        return round(avg_speed[0], 2)

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple[str, int]]:
        """Возврвщает список всех самолетов, у которых скорость выше средней."""
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT AVG(velocity) FROM aeroplanes;")
            avg_speed = cur.fetchall()[0]
            cur.execute(
                "SELECT * FROM aeroplanes WHERE velocity > %s ORDER BY velocity DESC;",
                (avg_speed,),
            )
            aeroplanes = cur.fetchall()
        conn.close()
        return aeroplanes

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple[Any, ...]]:
        """Возвращает список всех самолетов, в позывном которых содержатся переданные в метод символы."""
        conn = self._get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM aeroplanes WHERE callsign ILIKE %s ORDER BY callsign;",
                (f"%{keyword}%",),
            )
            airplanes_callsign = cur.fetchall()
        conn.close()
        return airplanes_callsign
