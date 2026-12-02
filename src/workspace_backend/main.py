from fastapi import FastAPI, status
from workspace_backend.api.v1.endpoints import users, products, projects

app = FastAPI(
    title="WorkSpace API",
    version="1.0.0"
)

@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {
        "message" : "home page"
    }

app.include_router(
    users.router,
    prefix="/api/v1/users",
    tags=["users"]
)


app.include_router(
    products.router,
    prefix="/api/v1/products",
    tags=["products"]
)

app.include_router(
    projects.router,
    prefix="/api/v1/projects",
    tags=["projects"]
)