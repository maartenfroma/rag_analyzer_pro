


from rag_components.helpers.ragdb_helper import get_connection
from rag_components.models.account import Account


class AccountDB:
    
    @classmethod
    def create_account(cls, account: Account):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return

            insert_sql = """
            INSERT INTO accounts (email, password_hash, full_name, role, status, subscription_type)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """
            cursor.execute(insert_sql, (account.email, account.password_hash, account.full_name, account.role, account.status, account.subscription_type))
            account_id = cursor.fetchone()[0]
            conn.commit()
            return account_id
            
        except Exception as e:
            raise
        
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()  
                
                
    @classmethod
    def get_account_by_id(cls, account_id: int):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return None

            select_sql = "SELECT id,email, password_hash, full_name, role, status, subscription_type, created_at, last_login FROM accounts WHERE id = %s"
            cursor.execute(select_sql, (account_id,))
            row = cursor.fetchone()
            if row:
                return Account(
                    id=row[0],
                    email=row[1],
                    password_hash=row[2],
                    full_name=row[3],
                    role=row[4],
                    status=row[5],
                    subscription_type=row[6],
                    created_at=row[7],
                    last_login=row[8]
                )
            return None
        except Exception as e:
            print(f"Error fetching account: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
                
            if conn:
                conn.close()    
                
                
    @classmethod
    def get_account_by_email(cls, email: str):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return None

            select_sql = "SELECT id,email, password_hash, full_name, role, status, subscription_type, created_at, last_login FROM accounts WHERE email = %s"
            cursor.execute(select_sql, (email,))
            row = cursor.fetchone()
            
            print("Fetched row:", row)
            print("Fetching account by email:", email)
            
            if row:
                return Account(
                    id=row[0],
                    email=row[1],
                    password_hash=row[2],
                    full_name=row[3],
                    role=row[4],
                    status=row[5],
                    subscription_type=row[6],
                    created_at=row[7],
                    last_login=row[8]
                )
            return None
        except Exception as e:
            print(f"Error fetching account: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
                
            if conn:
                conn.close()   
    
    @classmethod
    def update_last_login(cls, account_id: int):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return False

            update_sql = """UPDATE accounts 
            
            SET last_login = CURRENT_TIMESTAMP WHERE id = %s"""
            
            
            cursor.execute(update_sql, (account_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating last login: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
    @classmethod
    def update_password(cls, account_id: int, new_password_hash: str):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return False

            update_sql = "UPDATE accounts SET password_hash = %s WHERE id = %s"
            cursor.execute(update_sql, (new_password_hash, account_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating password: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    @classmethod
    def delete_account(cls, account_id: int):
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return False

            delete_sql = "DELETE FROM accounts WHERE id = %s"
            cursor.execute(delete_sql, (account_id,))
            conn.commit()
            return True
        
        except Exception as e:
            print(f"Error deleting account: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()    
                
                
    @classmethod
    def update_name(cls, account_id: int, new_full_name: str):
        
        try:
            conn = get_connection()
            cursor = conn.cursor() if conn else None
            
            if conn is None:
                print("No database connection")
                return False

            update_sql = "UPDATE accounts SET full_name = %s WHERE id = %s"
            cursor.execute(update_sql, (new_full_name, account_id))
            conn.commit()
            return True
        
        except Exception as e:
            print(f"Error updating name: {e}")
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()