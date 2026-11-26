class ModelRunner:
    def __init__(self, gp, percent=75):
        self.total_laps = 100

    def getGPTotalLaps(self):
        return self.total_laps

    def predict(self, strat, driver):
        return [1]*(len(strat)-1)