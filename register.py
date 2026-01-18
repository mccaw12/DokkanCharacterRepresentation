CLASS_REGISTRY = {}

def register(cls):
    CLASS_REGISTRY[cls.__name__] = cls
    return cls

def object_from_dict(data):
    cls = CLASS_REGISTRY[data["type"]]
    return cls.from_dict(data)