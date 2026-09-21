
class Registry:
    """ Maintains a Registry of what Objects are available
    for access. This is a name -> Object lookup for one kind
    of component."""

    def __init__(self, kind):
        self.kind = kind
        self._items = {}

    def add(self, name, obj):
        if name in self._items:
            raise KeyError(f"{self.kind} Registry Already has '{name}'")
        self._items[name] = obj

    def get(self, name):
        if name not in self._items:
            raise KeyError(f"Unknown {self.kind} '{name}', Available : {self.names()}")
        return self._items[name]

    def names(self):
        return sorted(self._items.keys())

    def register(self, name):
        """Decorator that registers the object
          under name and returns it unchanged."""
        def decorator(obj):
            self.add(name, obj)
            return obj
        return decorator
