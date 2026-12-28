from . import stage

print(stage.fixture())


def later():
    stage.missing()  # ERROR!
