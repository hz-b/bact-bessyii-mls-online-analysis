"""plot bpm turn by turn data

select maximum turns on the command line
"""
import asyncio
import datetime
import itertools

import numpy as np
import matplotlib.pyplot as plt
import sys

from bact_bessyii_mls_ophyd.devices.pp.bpm_collection import BPMCollection
from bact_bessyii_mls_ophyd.devices.pp.bpm import BPM


def get_bpm_names():
    bpm_names = [
        [
            f"BPMZ{bpm_index}{sector_name}R"
            for bpm_index in range(1, 8)
        ]
        for sector_name in (
                "D1", "T1",
                "D2", "T2",
                "D3", "T3",
                "D4",
                # UE 52
                "T4", "D5", "T5",
                "D6", "T6", "D7",
                #UE 51
                "T7", "D8", "T8"
        )
    ]
    bpm_names = list(itertools.chain(*bpm_names))
    bpm_names.remove("BPMZ5D6R")
    return bpm_names


def combine_data(bpm_data, max_turns):
    n_bpms = len(bpm_data)
    n_turns = len(bpm_data[0]["sum"])
    use_turns = min(n_turns, max_turns)
    data = np.empty([use_turns, n_bpms], dtype=np.uint32, order="F")
    data.fill(0)
    for col, dat in enumerate(bpm_data):
        data[:, col] = dat["sum"][:use_turns]
    return data


async def do_plot(bpm_col, *, max_turns:int):

    fig, ax = plt.subplots()

    sys.stdout.write("\n" + " " * 80)
    sys.stdout.flush()

    data = await bpm_col.read()
    collection = data["bpm-col"]["value"]["col"]
    data = combine_data(collection, max_turns)
    im = ax.imshow(data, cmap="viridis", vmin=0)
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("beam current")


    labels = [datum["name"] for datum in collection]
    ax.set_xticks(np.arange(len(labels)))
    ax.set_xticklabels(labels)

    # rotate + align
    plt.setp(
        ax.get_xticklabels(),
        rotation=45,
        ha="right",
        rotation_mode="anchor",
        # fontsize="small"
    )

    last_ts = datetime.datetime.now()
    while True:
        data = await bpm_col.read()
        read_ts = datetime.datetime.now()

        collection = data["bpm-col"]["value"]["col"]
        data = combine_data(collection, max_turns)
        processed_ts = datetime.datetime.now()

        im.set_data(data)
        fig.canvas.draw()
        fig.canvas.flush_events()
        drawn_ts = datetime.datetime.now()

        dt = drawn_ts - last_ts
        dt_read = read_ts - last_ts
        dt_processed =  processed_ts - read_ts
        dt_drawn = drawn_ts  - processed_ts

        sys.stdout.write(
            "\r"
            f"round time {dt.total_seconds():5.1f}: usage"
            f" read  {dt_read/dt *100:3.0f}%"
            f" process  {dt_processed/dt *100:3.0f}%"
            f" draw  {dt_drawn/dt *100:3.0f}%"
        )
        sys.stdout.flush()

        last_ts = datetime.datetime.now()

async def main(*,max_turns:int):
    bpm_names = get_bpm_names()
    devices = [BPM(prefix=f"{name}:", name=name, select_slice=slice(0, 4096)) for name in bpm_names]
    bpm_col = BPMCollection(name="bpm", devices=devices, combine_suffixes=["tbt"])

    await bpm_col.connect()

    await do_plot(bpm_col, max_turns=max_turns)


if __name__ == "__main__":
    import sys
    _, max_turns = sys.argv
    max_turns = int(max_turns)
    plt.ion()
    plt.show(block=False)

    asyncio.run(main(max_turns=max_turns))
