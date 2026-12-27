import unittest


class T(unittest.TestCase):
    def test_count(self) -> None:
        def f(a):
            return a

        def bad():
            return f(1, 2)

        self.assertRaises(TypeError, bad)
        with self.assertRaises(AttributeError):
            "x".nothing
        with self.assertRaises(TypeError):
            f()

    def test_defaults(self) -> None:
        def f(a):
            return a

        f.__defaults__ = (1,)
        self.assertEqual(f(), 1)
