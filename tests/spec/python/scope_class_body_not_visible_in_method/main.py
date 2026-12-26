# executionmodel 4.2: names of a class block are not visible in its methods
class Config:
    limit = 10
    doubled = limit * 2

    def get(self) -> int:
        return limit  # ERROR! undefined name

    def ok(self) -> int:
        return self.limit + Config.doubled
