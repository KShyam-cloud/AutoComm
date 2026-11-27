SERVICES = {}


class BaseService:
    name = None

    def run(self, data, **options):
        raise NotImplementedError


def register(cls):
    SERVICES[cls.name] = cls()
    return cls