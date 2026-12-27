# import.rst: module attributes are exactly the names bound in it
import cfg

cfg.debug
cfg.Settings.level.bit_length()
cfg.Settings.missing  # ERROR! no such class attribute
cfg.absent  # ERROR! no such module attribute
