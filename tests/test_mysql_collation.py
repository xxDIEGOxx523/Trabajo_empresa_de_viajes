import os
import unittest
from unittest.mock import patch, MagicMock

from src.persistencia import conexion


class MySQLCollationTests(unittest.TestCase):
    @patch.dict(os.environ, {"DB_BACKEND": "mysql"}, clear=False)
    @patch("src.persistencia.conexion._mysql_connector")
    def test_server_connection_requests_compatible_collation(self, connector_factory):
        connector = MagicMock()
        connector_factory.return_value = connector

        conexion.open_server_connection()

        self.assertEqual(
            connector.connect.call_args.kwargs["collation"],
            "utf8mb4_unicode_ci",
        )

    @patch.dict(os.environ, {"DB_BACKEND": "mysql"}, clear=False)
    @patch("src.persistencia.conexion._mysql_connector")
    def test_database_connection_requests_compatible_collation(self, connector_factory):
        connector = MagicMock()
        connector_factory.return_value = connector

        conexion.open_connection()

        self.assertEqual(
            connector.connect.call_args.kwargs["collation"],
            "utf8mb4_unicode_ci",
        )


if __name__ == "__main__":
    unittest.main()
