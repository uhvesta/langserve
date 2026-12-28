"""`yaml` is the installed package here, not `yaml.py` of the same directory."""
import yaml
from yaml import safe_load
from yaml.nodes import Node

print(yaml.dump({}), safe_load, Node)
