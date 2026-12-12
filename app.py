from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Quest FastAPI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = ""
    hearts: int = Field(..., ge=1, le=3)


quests_db: dict[int, dict] = {}
next_id = 1


@app.post("/quests", status_code=201)
def create_quest(quest: QuestCreate):
    global next_id
    quest_id = next_id
    next_id += 1
    record = {
        "id": quest_id,
        "title": quest.title,
        "description": quest.description,
        "hearts": quest.hearts,
    }
    quests_db[quest_id] = record
    return {"status": "success", "quest": record}


@app.get("/quests/{quest_id}")
def get_quest(quest_id: int):
    if quest_id not in quests_db:
        raise HTTPException(status_code=404, detail="Quest not found")
    return {"status": "success", "quest": quests_db[quest_id]}


@app.get("/", response_class=HTMLResponse)
def frontend():
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <title>Quest FastAPI Tester</title>
      <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 30px auto; padding: 0 16px; }
        input, button { padding: 8px; margin: 6px 0; width: 100%; }
        pre { background: #f4f4f4; padding: 12px; border-radius: 6px; }
      </style>
    </head>
    <body>
      <h2>Quest FastAPI Tester</h2>
      <h3>Create Quest (POST /quests)</h3>
      <input id="title" placeholder="Title (e.g. Slay the Slime King)" />
      <input id="desc" placeholder="Description (optional)" />
      <input id="hearts" type="number" placeholder="Hearts (1-3)" />
      <button onclick="createQuest()">Create Quest</button>

      <h3>Get Quest by ID (GET /quests/{id})</h3>
      <input id="qid" type="number" placeholder="Quest ID (e.g. 1 or 999)" />
      <button onclick="getQuest()">Fetch Quest</button>

      <h3>Last API Response</h3>
      <pre id="out">Waiting...</pre>

      <script>
        async function createQuest() {
          const body = {
            title: document.getElementById("title").value,
            description: document.getElementById("desc").value,
            hearts: Number(document.getElementById("hearts").value)
          };
          const res = await fetch("/quests", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body)
          });
          const data = await res.json();
          document.getElementById("out").textContent = JSON.stringify({ status: res.status, data }, null, 2);
        }

        async function getQuest() {
          const id = document.getElementById("qid").value;
          const res = await fetch(`/quests/${id}`);
          const data = await res.json();
          document.getElementById("out").textContent = JSON.stringify({ status: res.status, data }, null, 2);
        }
      </script>
    </body>
    </html>
    """
  
