from ai.intelligence.runtime.scan_loop import ScanLoop

class AIController:
    def __init__(self, state):
        self.state = state
        self.scanloop = ScanLoop()

    def run_scan(self):
        result = self.scanloop.run_once(manual=True)
        self.state.update(result)
        return result
