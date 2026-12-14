from rag_components.db_manager.table_manager import get_connection

class PasswordResetRepository:
    
   
    @classmethod
    def save_token(
        cls,
        account_id,
        token,
        expires_at
    ):
        conn = get_connection()

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO password_reset_tokens
                (
                    account_id,
                    token,
                    expires_at
                )
                VALUES (%s, %s, %s)
                """,
                (
                    account_id,
                    token,
                    expires_at
                )
            )

            conn.commit()

        finally:
            cursor.close()
            conn.close()
            
   

    @classmethod
    def get_by_token(cls, token):
        
        conn = get_connection()

        try:
            cursor = conn.cursor()

            print("SEARCH TOKEN:", token)

            cursor.execute(
                """
                SELECT *
                FROM password_reset_tokens
                WHERE token = %s
                """,
                (token,)
            )

            rows = cursor.fetchall()

            print("ROWS:", rows)

            if rows:
                return rows

            return None

        finally:
            cursor.close()
            conn.close()
            
            
    @classmethod
    def delete_token(
        cls,
        token
    ):
        conn = get_connection()

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE
                FROM password_reset_tokens
                WHERE token = %s
                """,
                (token,)
            )

            conn.commit()

        finally:
            cursor.close()
            conn.close()
            
            
    @classmethod
    def delete_expired_tokens(cls):

        conn = get_connection()

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE
                FROM password_reset_tokens
                WHERE expires_at < NOW()
                """
            )

            conn.commit()

        finally:
            cursor.close()
            conn.close()