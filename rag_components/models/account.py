from dataclasses import dataclass
from datetime import datetime

@dataclass
class Account:
    
    email: str
    password_hash: str
    
    full_name: str
    
    role: str="user"
    status: str="active"
    
    created_at: datetime=datetime.now()
    last_login: datetime=datetime.now() 
    
    subscription_type: str="free"
    
    id: int=None
        
    