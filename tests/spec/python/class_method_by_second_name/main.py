"""A class method given a second name in the class body takes the class there as well."""


class Model:
    @classmethod
    def _gql(cls, query, *args):
        return cls.__name__ + query

    gql = _gql


class Kind(Model):
    pass


print(Kind.gql(" a"), Model.gql(" b"), Kind().gql(" c"), Kind._gql(" d"))


def later():
    Kind.gql()  # ERROR!
