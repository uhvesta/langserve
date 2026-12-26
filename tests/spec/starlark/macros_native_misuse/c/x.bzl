# Macros: there is no package during a load.
X = native.package_name()  # ERROR native at load time
