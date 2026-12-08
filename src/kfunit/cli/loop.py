from kfunit.core.kf_board_context import KFBoardContext
import time
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=100)
    args = parser.parse_args()

    with KFBoardContext() as kf:
        if args.iterations == -1:
            args.iterations = 100000000 # effectively infinite loop if -1 is specified
        for i in range(0, args.iterations):
            kf.home(1,1)
            time.sleep(0.1)
            kf.block_until_done(1,1)

            kf.home(1,2)
            time.sleep(0.1)
            kf.block_until_done(1,2)

            kf.home(1,3)
            time.sleep(0.1)
            kf.block_until_done(1,3)

            kf.down(1,1,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,1)

            kf.down(1,2,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,2)

            kf.down(1,3,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,3)

            kf.up(1,1,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,1)

            kf.up(1,2,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,2)

            kf.up(1,3,1,66)
            time.sleep(0.1)
            kf.block_until_done(1,3)

            kf.zshake(1,1,3,2,1)
            time.sleep(0.1)
            kf.block_until_done(1,1)

            kf.zshake(1,2,3,2,1)
            time.sleep(0.1)
            kf.block_until_done(1,2)

            kf.zshake(1,3,3,2,1)
            time.sleep(0.1)
            kf.block_until_done(1,3)

            kf.yshake(1,1,1,3,1)
            time.sleep(0.1)
            kf.block_until_done(1,1)

            kf.yshake(1,2,1,3,1)
            time.sleep(0.1)
            kf.block_until_done(1,2)

            kf.yshake(1,3,1,3,1)
            time.sleep(0.1)
            kf.block_until_done(1,3)
        

if __name__ == "__main__":
    main()

