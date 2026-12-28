from vend.store.pagers import Pager
#                               ^ def: ../vend/store/pagers.py:1


def test_pager():
    assert Pager([1], retry=2).items == [1]
    Pager([1], again=2)  # ERROR!
