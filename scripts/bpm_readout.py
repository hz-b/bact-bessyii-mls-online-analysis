"""

Todo:
    make it a test
"""
import asyncio

from bact_bessyii_mls_online_analysis.apps.orbit_vibration_monitor.bpms import mls_bpms, connect, read



    
async def main():
    t_bpms = mls_bpms()
    await connect(t_bpms)
    data = await read(t_bpms)
    return data


if __name__ == "__main__":
    import pprint
    
    data = asyncio.run(main())
    pprint.pprint(data)


   

