# Run with svc/tests on the path: conftest is then the one there.
import conftest

conftest.live_config()
conftest.nowhere()  # ERROR!
