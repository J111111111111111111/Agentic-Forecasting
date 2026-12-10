from .fred import FredProvider
from .yahoo import YahooProvider
from .lseg import LsegProvider

PROVIDERS = {"fred": FredProvider, "yahoo": YahooProvider, "lseg": LsegProvider}
