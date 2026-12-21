#!/usr/bin/env python3
"""MHC-015 direction-control model with SC16IS752 reset behavior.
Logic-level only; not a register emulator or electrical simulation.
"""
from dataclasses import dataclass
import unittest

@dataclass(frozen=True)
class TransceiverPins:
    de: int
    re_n: int

class PortController:
    def __init__(self):
        self.raw_rts = 1  # SC16IS752 RTS is high after hardware reset
        self.armed = False # external hardware gate defaults LOW
        self.configured = False
        self.tx_active = False
    @property
    def control(self): return self.raw_rts & int(self.armed)
    @property
    def pins(self): return TransceiverPins(self.control, self.control)
    @property
    def state(self):
        if (self.pins.de,self.pins.re_n)==(0,0): return 'RECEIVE'
        if (self.pins.de,self.pins.re_n)==(1,1): return 'TRANSMIT'
        return 'INVALID'
    def configure(self):
        # Firmware programs EFCR[4]=1 (auto RTS) and EFCR[5]=1
        # (invert). NXP documents idle RTS=0 and TX RTS=1 in this mode.
        self.raw_rts = 0
        self.configured = True
    def arm(self):
        if not self.configured: raise RuntimeError("configure before arming")
        if self.tx_active: raise RuntimeError('cannot arm during transmit')
        self.armed = True
    def disarm(self):
        self.armed = False
    def begin_transmit(self):
        if not self.configured or not self.armed: raise RuntimeError("port not configured and armed")
        if self.tx_active: raise RuntimeError("transmit already active")
        self.raw_rts = 1
        self.tx_active = True
    def finish_transmit(self):
        if not self.tx_active: raise RuntimeError("no active transmit")
        self.raw_rts = 0
        self.tx_active = False

class MeshArbiter:
    def __init__(self, port_count=8):
        self.ports=[PortController() for _ in range(port_count)]
        self.owner=None
    def configure_all(self):
        for p in self.ports: p.configure()
    def arm_all(self):
        if not all(p.configured for p in self.ports): raise RuntimeError('all ports must be configured')
        for p in self.ports: p.arm()
    def acquire(self,index):
        if not 0 <= index < len(self.ports): raise IndexError(index)
        if self.owner is not None: raise RuntimeError('bus already owned')
        self.ports[index].begin_transmit(); self.owner=index
    def release(self,index):
        if self.owner != index: raise RuntimeError('only owner may release')
        self.ports[index].finish_transmit(); self.owner=None

class Tests(unittest.TestCase):
    def test_reset_rts_high_but_gate_safe(self):
        p=PortController(); self.assertEqual(p.raw_rts,1); self.assertFalse(p.armed)
        self.assertEqual((p.pins.de,p.pins.re_n),(0,0)); self.assertEqual(p.state,'RECEIVE')
    def test_cannot_arm_before_config(self):
        with self.assertRaises(RuntimeError): PortController().arm()
    def test_configured_idle_is_receive(self):
        p=PortController(); p.configure(); self.assertEqual(p.state,'RECEIVE')
    def test_arm_after_config(self):
        p=PortController(); p.configure(); p.arm(); self.assertEqual(p.state,'RECEIVE')
    def test_tx_truth_table(self):
        p=PortController(); p.configure(); p.arm(); p.begin_transmit()
        self.assertEqual((p.pins.de,p.pins.re_n),(1,1)); self.assertEqual(p.state,'TRANSMIT')
    def test_finish_returns_receive(self):
        p=PortController(); p.configure(); p.arm(); p.begin_transmit(); p.finish_transmit()
        self.assertEqual(p.state,'RECEIVE')
    def test_disarm_during_tx_safes_driver(self):
        p=PortController(); p.configure(); p.arm(); p.begin_transmit(); p.disarm()
        self.assertEqual((p.pins.de,p.pins.re_n),(0,0))
    def test_unarmed_tx_rejected(self):
        p=PortController(); p.configure()
        with self.assertRaises(RuntimeError): p.begin_transmit()
    def test_double_tx_rejected(self):
        p=PortController(); p.configure(); p.arm(); p.begin_transmit()
        with self.assertRaises(RuntimeError): p.begin_transmit()
    def test_finish_without_tx_rejected(self):
        p=PortController(); p.configure()
        with self.assertRaises(RuntimeError): p.finish_transmit()
    def test_bus_arbitration(self):
        b=MeshArbiter(); b.configure_all(); b.arm_all(); b.acquire(0)
        with self.assertRaises(RuntimeError): b.acquire(1)
        b.release(0); b.acquire(1); self.assertEqual(b.owner,1)
    def test_all_ports_must_be_configured_before_global_arm(self):
        b=MeshArbiter(); b.ports[0].configure()
        with self.assertRaises(RuntimeError): b.arm_all()
    def test_only_owner_releases(self):
        b=MeshArbiter(); b.configure_all(); b.arm_all(); b.acquire(2)
        with self.assertRaises(RuntimeError): b.release(3)

if __name__=='__main__': unittest.main(verbosity=2)