from kfunit.core.kf_board_context import KFBoardContext

def donut_fryer_demo_play():
    with KFBoardContext() as kf:
        kf.home(device=1, unit=2)
        kf.home(device=1, unit=3)
        kf.block_until_done(device=1, unit=2)
        kf.block_until_done(device=1, unit=3)

        kf.down(device=1, unit=2, preset=1, turns=90)
        kf.down(device=1, unit=3, preset=1, turns=90)
        kf.block_until_done(device=1, unit=2)
        kf.block_until_done(device=1, unit=3)

        kf.wait(device=1, unit=2, five_seconds=3)
        kf.wait(device=1, unit=3, five_seconds=3)
        kf.block_until_done(device=1, unit=2)
        kf.block_until_done(device=1, unit=3)

        kf.up(device=1, unit=2, preset=1, turns=90)
        kf.up(device=1, unit=3, preset=1, turns=90)
        kf.block_until_done(device=1, unit=2)
        kf.block_until_done(device=1, unit=3)

        kf.zshake(device=1, unit=2, preset=3, count=2, set=2)
        kf.zshake(device=1, unit=3, preset=3, count=2, set=2)
        kf.block_until_done(device=1, unit=2)
        kf.block_until_done(device=1, unit=3)