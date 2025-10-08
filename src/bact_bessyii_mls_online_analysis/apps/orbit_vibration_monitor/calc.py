from numpy import fft

from .model import (
    BPMSpectrum,
    BPMSpectrumPlane,
    BPMData
)


def data_to_spectrum(data):
    """
    Todo: make it async
    """
    r = fft.rfft(data) # / (len(data)//2)
    return r


def bpm_data_to_spectrum(data: BPMData) -> BPMSpectrum:
    """
    Todo: make it async
    """
    x_spec = data_to_spectrum(data.x.values)
    y_spec = data_to_spectrum(data.y.values)

    return BPMSpectrum(
        name=data.name,
        x=BPMSpectrumPlane(values=x_spec, valid=True),
        y=BPMSpectrumPlane(values=y_spec, valid=True),
    )


__all__ = ["bpm_data_to_spectrum"]
