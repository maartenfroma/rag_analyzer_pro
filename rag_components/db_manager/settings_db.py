from rag_components.helpers.ragdb_helper import get_connection
from rag_components.models.account import Account
from psycopg2.extras import RealDictCursor


class SettingsDB:
    
    @classmethod
    def get_settings_by_account_id(cls, account_id):
        
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None

        if cursor is None:
            print("No database connection")
            return None

        try:
            cursor.execute(
                "SELECT * FROM account_settings WHERE account_id = %s",
                (account_id,)
            )
            row = cursor.fetchone()
            return row
        
        
        except Exception as e:
            print(f"Error fetching settings: {e}")
            return None
        
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
                
    @classmethod
    def update_settings(
        cls,
        account_id: int,
        settings: dict
    ):

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None

        if cursor is None:
            print("No database connection")
            return

        try:
            cursor.execute("""
                    UPDATE account_settings
                    SET
                        dark_mode = %s,
                        compact_mode = %s,
                        default_model = %s,
                        temperature = %s,
                        max_chunks = %s,
                        reranking = %s,
                        max_upload_size = %s,
                        email_notifications = %s,
                        upload_notifications = %s,
                        analysis_notifications = %s,
                        system_notifications = %s
                    WHERE account_id = %s
                """, (
                    settings["dark_mode"],
                    settings["compact_mode"],
                    settings["default_model"],
                    settings["temperature"],
                    settings["max_chunks"],
                    settings["reranking"],
                    settings["max_upload_size"],
                    settings["email_notifications"],
                    settings["upload_notifications"],
                    settings["analysis_notifications"],
                    settings["system_notifications"],
                    account_id
                ))

            conn.commit()
        except Exception as e:
            print(f"Error updating settings: {e}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
    @classmethod
    def create_default_settings(
        cls,
        account_id
    ):
        conn = get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO account_settings (
                    account_id
                )
                VALUES (%s)
                """,
                (account_id,)
            )

            conn.commit()

        finally:

            cursor.close()
            conn.close()
                    
                    
        