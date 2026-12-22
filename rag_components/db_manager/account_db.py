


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
            INSERT INTO accounts (email, password_hash, full_name, role, status, subscription_type, subscription_tier, document_limit, question_limit, subscription_status, stripe_customer_id, stripe_subscription_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """
            cursor.execute(insert_sql, (account.email, account.password_hash, account.full_name, account.role, account.status, account.subscription_type, account.subscription_tier, account.document_limit, account.question_limit, account.subscription_status, account.stripe_customer_id, account.stripe_subscription_id))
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
                
        # =====================================================
    # STRIPE: UPDATE SUBSCRIPTION BY EMAIL
    # =====================================================

    @classmethod
    def update_subscription_by_email(
        cls,
        email: str,
        subscription_tier: str,
        document_limit: int,
        question_limit: int,
        subscription_status: str,
        stripe_customer_id: str,
        stripe_subscription_id: str
    ) -> bool:

        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise RuntimeError("No database connection")

            cursor = conn.cursor()

            update_sql = """
                UPDATE accounts
                SET
                    subscription_tier = %s,
                    document_limit = %s,
                    question_limit = %s,
                    subscription_status = %s,
                    stripe_customer_id = %s,
                    stripe_subscription_id = %s
                WHERE LOWER(email) = LOWER(%s)
                RETURNING id
            """

            cursor.execute(
                update_sql,
                (
                    subscription_tier,
                    document_limit,
                    question_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id,
                    email
                )
            )

            updated = cursor.fetchone() is not None

            if not updated:
                conn.rollback()
                return False

            conn.commit()
            return True

        except Exception:
            if conn:
                conn.rollback()
            raise

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()


    # =====================================================
    # STRIPE: UPDATE SUBSCRIPTION BY STRIPE ID
    # =====================================================

    @classmethod
    def update_subscription_by_stripe_id(
        cls,
        stripe_subscription_id: str,
        subscription_tier: str,
        document_limit: int,
        question_limit: int,
        subscription_status: str,
        stripe_customer_id: str
    ) -> bool:

        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise RuntimeError("No database connection")

            cursor = conn.cursor()

            update_sql = """
                UPDATE accounts
                SET
                    subscription_tier = %s,
                    document_limit = %s,
                    question_limit = %s,
                    subscription_status = %s,
                    stripe_customer_id = %s
                WHERE stripe_subscription_id = %s
                RETURNING id
            """

            cursor.execute(
                update_sql,
                (
                    subscription_tier,
                    document_limit,
                    question_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id
                )
            )

            updated = cursor.fetchone() is not None

            if not updated:
                conn.rollback()
                return False

            conn.commit()
            return True

        except Exception:
            if conn:
                conn.rollback()
            raise

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()
                
                
    @classmethod
    def get_account_by_id(cls, account_id: int):
        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise RuntimeError("No database connection")

            cursor = conn.cursor()

            select_sql = """
                SELECT
                    id,
                    email,
                    password_hash,
                    full_name,
                    role,
                    status,
                    subscription_type,
                    created_at,
                    last_login,
                    subscription_tier,
                    document_limit,
                    question_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id
                FROM accounts
                WHERE id = %s
            """

            cursor.execute(select_sql, (account_id,))
            row = cursor.fetchone()

            if not row:
                return None

            return Account(
                id=row[0],
                email=row[1],
                password_hash=row[2],
                full_name=row[3],
                role=row[4],
                status=row[5],
                subscription_type=row[6],
                created_at=row[7],
                last_login=row[8],
                subscription_tier=row[9],
                document_limit=row[10],
                question_limit=row[11],
                subscription_status=row[12],
                stripe_customer_id=row[13],
                stripe_subscription_id=row[14]
            )

        except Exception as e:
            print(f"Error fetching account by ID: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
    @classmethod
    def get_account_by_email(cls, email: str):
        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise RuntimeError("No database connection")

            cursor = conn.cursor()

            select_sql = """
                SELECT
                    id,
                    email,
                    password_hash,
                    full_name,
                    role,
                    status,
                    subscription_type,
                    created_at,
                    last_login,
                    subscription_tier,
                    document_limit,
                    question_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id
                FROM accounts
                WHERE LOWER(email) = LOWER(%s)
            """

            cursor.execute(select_sql, (email,))
            row = cursor.fetchone()

            if not row:
                return None

            return Account(
                id=row[0],
                email=row[1],
                password_hash=row[2],
                full_name=row[3],
                role=row[4],
                status=row[5],
                subscription_type=row[6],
                created_at=row[7],
                last_login=row[8],
                subscription_tier=row[9],
                document_limit=row[10],
                question_limit=row[11],
                subscription_status=row[12],
                stripe_customer_id=row[13],
                stripe_subscription_id=row[14]
            )

        except Exception as e:
            print(f"Error fetching account by email: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
                
                
    