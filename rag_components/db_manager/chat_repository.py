from rag_components.db_manager.db_connection import get_connection
from rag_components.models.chat_data_model import ChatData

class ChatRepository:

    @staticmethod
    def save(chat: ChatData):

        conn = get_connection()
        cursor=None

        try:
            if conn is None:
                print("No database connection")
                return
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO chat_history (
                    account_id,
                    question,
                    answer,
                    created_at
                )
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (
                    chat.account_id,
                    chat.question,
                    chat.answer,
                    chat.created_at
                )
            )

            chat_id = cursor.fetchone()[0]

            conn.commit()

            return chat_id

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()
                
    @staticmethod
    def get_by_account_id(account_id: int):

        conn = get_connection()
        cursor = None

        try:
            if conn is None:
                print("No database connection")
                return []
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT id, account_id, question, answer, created_at
                FROM chat_history
                WHERE account_id = %s
                ORDER BY created_at DESC
                """
            ,
            (account_id,))

            rows = cursor.fetchall()
            chats = []
            for row in rows:
                chat = ChatData(
                    id=row[0],
                    account_id=row[1],
                    question=row[2],
                    answer=row[3],
                    created_at=row[4]
                )
                chats.append(chat)

            return chats

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()
                
                
    # Delete all chat records from the database
    @staticmethod
    def delete_by_account_id(account_id: int):
        conn = get_connection()
        cursor = None

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM chat_history WHERE account_id = %s", (account_id,)  )
            conn.commit()
            
            print(f"All chat records for account_id {account_id} have been deleted from the database.")
            
            
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
    @staticmethod
    def get_chat_count_by_id(account_id: int):

        conn = get_connection()
        cursor = None

        try:
            if conn is None:
                print("No database connection")
                return 0
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM chat_history
                WHERE account_id = %s
                """,
                (account_id,)
            )

            count = cursor.fetchone()[0]
            return count

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()    