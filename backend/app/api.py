from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator


todos = [
    {
        "id": "1",
        "item": "Read a book."
    },
    {
        "id": "2",
        "item": "Cycle around town."
    }
]

MAX_ITEM_LENGTH = 200


class TodoBase(BaseModel):
    item: str

    @field_validator("item")
    @classmethod
    def validate_item(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("item must not be empty")
        if len(value) > MAX_ITEM_LENGTH:
            raise ValueError(f"item must be at most {MAX_ITEM_LENGTH} characters")
        return value


class TodoCreate(TodoBase):
    pass


class TodoUpdate(TodoBase):
    pass


app = FastAPI()

origins = [
    "http://localhost:5173",
    "localhost:5173"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to your todo list."}


@app.get("/todo", tags=["todos"])
async def get_todos() -> dict:
    return { "data": todos }


@app.post("/todo", tags=["todos"])
async def add_todo(todo: TodoCreate) -> dict:
    next_id = max((int(t["id"]) for t in todos), default=0) + 1
    todos.append({"id": str(next_id), "item": todo.item})
    return {
        "data": { "Todo added." }
    }


@app.put("/todo/{id}", tags=["todos"])
async def update_todo(id: int, body: TodoUpdate) -> dict:
    for todo in todos:
        if int(todo["id"]) == id:
            todo["item"] = body.item
            return {
                "data": f"Todo with id {id} has been updated."
            }

    return {
        "data": f"Todo with id {id} not found."
    }


@app.delete("/todo/{id}", tags=["todos"])
async def delete_todo(id: int) -> dict:
    for todo in todos:
        if int(todo["id"]) == id:
            todos.remove(todo)
            return {
                "data": f"Todo with id {id} has been removed."
            }

    return {
        "data": f"Todo with id {id} not found."
    }
