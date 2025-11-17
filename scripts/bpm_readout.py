"""

Todo:
    make it a test
"""
import asyncio
from dataclasses import asdict, dataclass
import datetime
from typing import Sequence
import sys
import numpy as np

from bact_bessyii_mls_online_analysis.apps.orbit_vibration_monitor.bpms import bessyii_bpms, concatenate, connect,read
from bact_bessyii_mls_online_analysis.apps.orbit_vibration_monitor.calc import bpm_data_to_spectrum
from bact_bessyii_mls_online_analysis.apps.orbit_vibration_monitor.model import BPMData, BPMDataPlane


@dataclass
class Collection:
    col: Sequence[BPMData]
    timestamp: int


def save_collection_to_hdf5(fp, *,  collection: Collection, name:str):
    # Create a group per collection
    collection_group = fp.create_group(name)
    collection_group.attrs['timestamp'] = collection.timestamp

    for bpm_idx, bpm_data in enumerate(collection.col):
        # Create subgroup for each BPMData object
        bpm_group = collection_group.create_group(f'bpm_{bpm_data.name}')
        bpm_group.attrs['name'] = bpm_data.name
        bpm_group.attrs['timestamp'] = bpm_data.timestamp

        # Store x and y values
        bpm_group.create_dataset(
            'x',
            data=np.array(bpm_data.x.values),
            compression='gzip',
            compression_opts=9,
            shuffle=True
        )
        bpm_group.create_dataset(
            'y',
            data=np.array(bpm_data.y.values),
            compression='gzip',
            compression_opts=9,
            shuffle=True
        )


async def main(n_readings: int=10):
    stream = sys.stdout

    t_bpms = bessyii_bpms()
    # print ("bpms ", [t_bpm.name for t_bpm in t_bpms])
    await connect(t_bpms, timeout=10)

    async def _read(t):
        start = datetime.datetime.now()
        r = await read(t_bpms, timeout=12)
        end = datetime.datetime.now()
        print(f"Reading bpm data took {end - start}")
        stream.write(".")
        stream.flush()
        await asyncio.sleep(.1)
        return r

    collection = [await _read(t_bpms) for i in range(n_readings)]
    transposed = map(list, zip(*collection))
    data = [concatenate(t) for t in transposed]

    stream.write(":")
    stream.write("\n")
    return data
    spec = [bpm_data_to_spectrum(d) for d in data]
    return specs



if __name__ == "__main__":
    import pprint
    import jsons
    import json
    import h5py
    import time

    filename = sys.argv[1]

    # pprint.pprint(data[9])

    with h5py.File(filename, 'w') as fp:
        # repeat the measurement
        for idx in range(1):
            # will concatenate the data internally
            data = asyncio.run(main(n_readings=1))
            save_collection_to_hdf5(
                fp,
                collection=Collection(col=data, timestamp=time.time()),
                name=f"reading_test_{idx:03d}"
            )
