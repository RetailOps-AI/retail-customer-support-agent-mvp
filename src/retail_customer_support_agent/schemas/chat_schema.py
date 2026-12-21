from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    message: str = Field(
        min_length=1,
        max_length=1000
    )


class ChatResponse(BaseModel):

    message: str