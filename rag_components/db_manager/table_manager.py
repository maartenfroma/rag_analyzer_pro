import sys
sys.path.append("/app")
from psycopg2.extras import RealDictCursor

from rag_components.db_manager.db_connection import get_connection



class DBCreateTable:
    
    
    @classmethod
    def create_table_documents(cls):
        
        
        conn = None
        cursor = None
        
        create_table_sql = """
                            CREATE TABLE IF NOT EXISTS documents (
                            id SERIAL PRIMARY KEY,
                            account_id INTEGER REFERENCES accounts(id),
                            file_name VARCHAR(255) NOT NULL,
                            file_size BIGINT DEFAULT 0,
                            chunk_count INTEGER DEFAULT 0,
                            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            embedding_model VARCHAR(100),
                            status VARCHAR(50)
                                )
                                """
                                
        try:
            conn = get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
            
            if conn is None:
                print("No database connection")
                return
            
            if cursor is None:
                print("No database connection")
                return
            
            # Execute the SQL statement to create the table if it doesn't exist
            cursor.execute(create_table_sql)
            conn.commit()
            
            
        except Exception as e:
            print(f"Error creating table: {e}")
        
        # Close the cursor and connection if they were opened
        finally:
            if cursor:
                cursor.close()
                conn.close()
                
                
    @classmethod
    def create_table_chat(cls):
        
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
        
        if conn is None:
            print("No database connection")
            return
        
        create_table_sql = """
                           CREATE TABLE IF NOT EXISTS chat_history (
                                id SERIAL PRIMARY KEY,
                                account_id INTEGER NOT NULL,
                                question TEXT NOT NULL,
                                answer TEXT NOT NULL,
                                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                            )
                                                            """
                                                            
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
            
            if cursor is None:
                print("No database connection")
                return
            
            cursor.execute(create_table_sql)
            conn.commit()
            
        except Exception as e:
            print(f"Error creating table: {e}")
        
        finally:
            if cursor:
                cursor.close()
                conn.close()
                
    @classmethod
    def create_table_accounts(cls):
        
        conn=None
        cursor=None
        
        try:
            conn=get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
            
            if cursor is None:
                print("No database connection")
                return

            create_table_sql = """
            
            CREATE TABLE IF NOT EXISTS accounts (
                
                id SERIAL PRIMARY KEY,
                
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,

                 full_name VARCHAR(255),

                role VARCHAR(50) DEFAULT 'user',
                status VARCHAR(50) DEFAULT 'active',

                subscription_type VARCHAR(50) DEFAULT 'free',

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,

                subscription_tier VARCHAR(20) DEFAULT 'free',
                document_limit INTEGER DEFAULT 5,
                question_limit INTEGER DEFAULT 5,
                subscription_status VARCHAR(20) DEFAULT 'active',
                stripe_customer_id VARCHAR(255),
                stripe_subscription_id VARCHAR(255)
                
                               );
                               
                               
            """
            cursor.execute(create_table_sql)
            conn.commit()
                                
                                
        except Exception as e:
            print(f"Error creating table: {e}")
        
        finally:
            if cursor:
                cursor.close()
                conn.close()
                
    @classmethod
    def create_table_acc_settings(cls): 
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
        
        if cursor is None:
            print("No database connection")
            return

        create_table_sql = """
                           CREATE TABLE IF NOT EXISTS account_settings (
                            id SERIAL PRIMARY KEY,
                            account_id INT UNIQUE REFERENCES accounts(id),

                            dark_mode BOOLEAN DEFAULT FALSE,
                            compact_mode BOOLEAN DEFAULT FALSE,

                            default_model VARCHAR(50) DEFAULT 'Gemini',
                            temperature FLOAT DEFAULT 0.3,
                            max_chunks INT DEFAULT 5,
                            reranking BOOLEAN DEFAULT TRUE,

                            max_upload_size INT DEFAULT 50,

                            email_notifications BOOLEAN DEFAULT TRUE,
                            upload_notifications BOOLEAN DEFAULT TRUE,
                            analysis_notifications BOOLEAN DEFAULT TRUE,
                            system_notifications BOOLEAN DEFAULT FALSE
                        );
                                                            """

        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor) if conn else None
            
            if cursor is None:
                print("No database connection")
                return
            
            cursor.execute(create_table_sql)
            conn.commit()
            
        except Exception as e:
            print(f"Error creating table: {e}")
        
        finally:
            if cursor:
                cursor.close()
                conn.close()    
                
                
    @classmethod
    def create_table_password_reset_tokens(cls):

        conn = get_connection()

        if conn is None:
            print("No database connection")
            return

        try:

            cursor = conn.cursor()

            create_table_sql = """
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id SERIAL PRIMARY KEY,

                account_id INTEGER NOT NULL
                REFERENCES accounts(id)
                ON DELETE CASCADE,

                token VARCHAR(255) UNIQUE NOT NULL,

                expires_at TIMESTAMP NOT NULL,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """

            cursor.execute(create_table_sql)
            conn.commit()

        except Exception as e:
            print(f"Error creating table: {e}")

        finally:
            cursor.close()
            conn.close()