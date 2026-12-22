from dataclasses import dataclass
from datetime import datetime
from rag_components.helpers.stripe_plan_helper import (VALID_SUBSCRIPTION_STATUSES, VALID_SUBSCRIPTION_TIERS, ACCESS_GRANTING_STATUSES)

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
    subscription_tier: str="free"
    document_limit: int=5,
    question_limit: int=20,
    
    subscription_status: str="active"
    stripe_customer_id: str | None = None   
    stripe_subscription_id: str | None = None  
    
    id: int | None = None
    
     # Post-initialization to validate subscription details
    def __post_init__(self):
        
        # Ensure subscription status and tier are valid
        if self.subscription_status not in VALID_SUBSCRIPTION_STATUSES:
            raise ValueError(f"Invalid subscription status: {self.subscription_status}")
        
        # Ensure subscription tier is valid
        if self.subscription_tier not in VALID_SUBSCRIPTION_TIERS:
            raise ValueError(f"Invalid subscription tier: {self.subscription_tier}")
    
    # Check if the account has access based on subscription status
    def has_access(self) -> bool:
        
        return self.subscription_status in ACCESS_GRANTING_STATUSES
    
    # Check if the account has a paid subscription
    def is_paid_subscription(self) -> bool:
        return self.subscription_tier != "free" 
    
    # Check if the account can process payments based on access and subscription tier
    def can_process_invoices(self) -> bool:
        
        # The account can process payments if it has access and is on a paid subscription tier
        return self.has_access() and self.subscription_tier != "free"
        
    