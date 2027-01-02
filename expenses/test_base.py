from django.conf import settings
from django.db import connection
from django.test import TestCase


class FinoraDatabaseTestCase(TestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        database_name = str(
            connection.settings_dict["NAME"]
        )

        if connection.vendor != "sqlite" or not (
            database_name == ":memory:"
            or (
                database_name.startswith("file:")
                and "mode=memory" in database_name
            )
        ):
            raise RuntimeError(
                "Tests require an in-memory SQLite database."
            )

        scripts_directory = (
            settings.BASE_DIR / "database" / "scripts"
        )

        schema_files = [
            "001_create_category.sql",
            "002_create_expense.sql",
        ]

        with connection.cursor() as cursor:
            for filename in schema_files:
                sql_file = scripts_directory / filename

                sql = sql_file.read_text(
                    encoding="utf-8-sig"
                )

                cursor.execute(sql)