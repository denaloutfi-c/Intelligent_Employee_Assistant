import pyodbc


class DataBase:
    def __init__(
        self,
        server,
        database,
        username,
        password,
        driver="{ODBC Driver 17 for SQL Server}",
    ):
        self.connection_string = f"DRIVER={driver};SERVER={server};DATABASE={database};UID={username};PWD={password}"

    def fetch_one(self, query, params=None):
        with pyodbc.connect(self.connection_string) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or [])
            row = cursor.fetchone()
            if not row:
                return None

            return dict(zip([c[0] for c in cursor.description], row))

    def fetch_all(self, query, params=None):
        with pyodbc.connect(self.connection_string) as conn:
            cur = conn.cursor()
            cur.execute(query, params or [])
            columns = [c[0] for c in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]

    def execute(self, query, params=None):
        with pyodbc.connect(self.connection_string) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or [])
            conn.commit()
            return cursor.rowcount


"""


class DataBase:
    def __init__(self, server, database, username, password, driver="{ODBC Driver 17 for SQL Server}"):
        self.connection_string = f"DRIVER={driver};SERVER={server};DATABASE={database};UID={username};PWD={password}"
        self.conn = None

    def connect(self):
        if not self.conn:
            self.conn = pyodbc.connect(self.connection_string)
        return self.conn

    def cursor(self):
        return self.connect().cursor()

"""
