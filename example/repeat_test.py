import argparse
import time
from kfunit.core.kf_board_context import KFBoardContext

CONTROLLER_IP = "192.168.1.201"
MODBUS_PORT = 502
REPEAT_COUNT = 200
TURNS = 85

def main():
    parser = argparse.ArgumentParser(description="Send down command to controller.")
    parser.add_argument("--dry", action="store_true", help="Dry run, do not send command.")
    ns : argparse.Namespace = parser.parse_args()

    with KFBoardContext(CONTROLLER_IP, MODBUS_PORT) as ctx:
        if not ns.dry:
            ctx.home(device=1, unit=2)
            ctx.home(device=1, unit=3)

            ctx.block_until_done(device=1, unit=2)
            ctx.block_until_done(device=1, unit=3)

        for i in range(0, REPEAT_COUNT):
            if not ns.dry:
                ctx.down(device=1, unit=2, preset=1, turns=TURNS)
                ctx.down(device=1, unit=3, preset=1, turns=TURNS)
                ctx.up(device=1, unit=2, preset=1, turns=TURNS)
                ctx.up(device=1, unit=3, preset=1, turns=TURNS)

                ctx.block_until_done(device=1, unit=2)
                ctx.block_until_done(device=1, unit=3)

                print("current iteration: {}".format(i))

if __name__ == "__main__":
    main()
