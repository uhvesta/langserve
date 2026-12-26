def setup_module(module):
    module.T.classcount = 0


class T:
    @classmethod
    def setup_class(cls):
        cls.classcount += 1

    def test(self):
        assert self.classcount == 1
