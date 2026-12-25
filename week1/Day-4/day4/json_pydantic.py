import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set")

client=Groq(api_key=my_api_key)

model="openai/gpt-oss-120b"
role="user"

##Structuring

from pydantic import BaseModel


class Ticket(BaseModel):
    name: str
    email: str
    issue: str
schema=Ticket.model_json_schema()




response_format={
    "type":"json_object"
}

system_prompt=f"""
Extract the name, email, and issue from the support ticket. Return only valid JSON matching this schema: {schema}"""

prompt="""Ticket:
Name: Alex Example
Email: alex@example.com
Issue: I cannot reset my password."""

message_system={
    "role":"system",
    "content":system_prompt
}
message_user={
    "role":"user",
    "content":prompt
}
messages=[message_system,message_user]

response=client.chat.completions.create(model=model,messages=messages, response_format=response_format)

if not response.choices:
    raise RuntimeError("The model returned no choices.")

content=response.choices[0].message.content
if content is None:
    raise RuntimeError("The model returned no JSON content.")

ticket=Ticket.model_validate_json(content)
print(ticket.model_dump_json())
