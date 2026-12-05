from .common import *  # noqa: F401,F403
from .ui import *  # noqa: F401,F403
from .net import *  # noqa: F401,F403
from .prompt import *  # noqa: F401,F403
from .arp import *  # noqa: F401,F403
from .transport import *  # noqa: F401,F403
from .actions import *  # noqa: F401,F403
from .cli import *  # noqa: F401,F403




if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        clear()
        print(color(
            f"\n  [!] OArmor interrupted.  "
            f"{DEV}  ·  {SITE}\n",
            C.YELLOW))
        sys.exit(0)
