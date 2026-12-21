from dataclasses import dataclass, field

@dataclass(frozen=True)
class CustomerContext:
    user_id: str
    customer_id:str
    username: str
    role:str
    access_token: str = field(repr=False)
