from app.state import AppState
from app.controller import AppController

def create_app():
    state = AppState()
    controller = AppController(state)
    return state, controller
