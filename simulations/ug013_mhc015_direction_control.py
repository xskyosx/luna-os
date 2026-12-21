#!/usr/bin/env python3
"""UG-013 MHC-015 logic-level RS-485 direction-control model.
This is not a register-level SC16IS752 emulator or electrical simulation.
"""
from dataclasses import dataclass
import unittest

@dataclass(frozen=True)
class TransceiverPins:
    de: int
    re_n: int

def pins_from_rts(rts: int) -> TransceiverPins:
    if rts not in (0, 1):
        raise ValueError("RTS must be logic 0 or 1")
    return TransceiverPins(de=rts, re_n=rts)

def mode(pins: TransceiverPins) -> str:
    if (pins.de, pins.re_n) == (0, 0): return "RECEIVE"
    if (pins.de, pins.re_n) == (1, 1): return "TRANSMIT"
    return "INVALID"

class PortController:
    def __init__(self):
        self.rts = 0  # external pull-down: safe while reset
        self.configured = False
        self.tx_active = False
    @property
    def pins(self): return pins_from_rts(self.rts)
    @property
    def state(self): return mode(self.pins)
    def configure(self):
        self.configured = True
        self.rts = 0
        self.tx_active = False
    def begin_transmit(self):
        if not self.configured: raise RuntimeError("configure first")
        if self.tx_active: raise RuntimeError("transmit already active")
        self.rts = 1
        self.tx_active = True
    def finish_transmit(self):
        if not self.tx_active: raise RuntimeError("no active transmit")
        self.tx_active = False
        self.rts = 0

class MeshArbiter:
    def __init__(self, port_count=8):
        self.ports = [PortController() for _ in range(port_count)]
        self.owner = None
    def configure_all(self):
        for port in self.ports: port.configure()
    def acquire(self, index):
        if not 0 <= index < len(self.ports): raise IndexError(index)
        if self.owner is not None: raise RuntimeError("bus already owned")
        self.ports[index].begin_transmit()
        self.owner = index
    def release(self, index):
        if self.owner != index: raise RuntimeError("only owner may release")
        self.ports[index].finish_transmit()
        self.owner = None

class Tests(unittest.TestCase):
    def test_reset_safe(self):
        p=PortController(); self.assertEqual(p.state, 'RECEIVE')
        self.assertEqual((p.pins.de,p.pins.re_n),(0,0))
    def test_unconfigured_tx_rejected(self):
        with self.assertRaises(RuntimeError): PortController().begin_transmit()
    def test_idle_receive(self):
        p=PortController(); p.configure(); self.assertEqual(p.state,'RECEIVE')
    def test_tx_truth_table(self):
        p=PortController(); p.configure(); p.begin_transmit()
        self.assertEqual((p.pins.de,p.pins.re_n),(1,1))
        self.assertEqual(p.state,'TRANSMIT')
    def test_return_to_receive(self):
        p=PortController(); p.configure(); p.begin_transmit(); p.finish_transmit()
        self.assertEqual(p.state,'RECEIVE')
    def test_double_tx_rejected(self):
        p=PortController(); p.configure(); p.begin_transmit()
        with self.assertRaises(RuntimeError): p.begin_transmit()
    def test_finish_without_tx_rejected(self):
        p=PortController(); p.configure()
        with self.assertRaises(RuntimeError): p.finish_transmit()
    def test_bus_arbitration(self):
        b=MeshArbiter(); b.configure_all(); b.acquire(0)
        with self.assertRaises(RuntimeError): b.acquire(1)
        b.release(0); b.acquire(1); self.assertEqual(b.owner,1)
    def test_only_owner_releases(self):
        b=MeshArbiter(); b.configure_all(); b.acquire(2)
        with self.assertRaises(RuntimeError): b.release(3)
    def test_invalid_rts(self):
        with self.assertRaises(ValueError): pins_from_rts(2)

if __name__ == '__main__': unittest.main(verbosity=2)