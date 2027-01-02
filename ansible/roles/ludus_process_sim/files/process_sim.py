#!/usr/bin/env python3
"""Modbus TCP tank-and-pump process simulator.

Holding registers (0-based client address; pymodbus maps client address N to
datastore index N+1):
  0  tank level percent (0-100)
  1  pump state (0 stopped, 1 running), set by the controller
  2  level setpoint percent
  3  inlet valve (0 closed, 1 open)

Every client write is logged with the client's address.
"""

from __future__ import annotations

import argparse
import asyncio
import contextvars
import logging
import logging.handlers
import sys
import time

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusServerContext,
    ModbusSlaveContext,
)
from pymodbus.server import ModbusTcpServer
from pymodbus.server.requesthandler import ServerRequestHandler

REGISTER_NAMES = {0: "tank_level", 1: "pump_state", 2: "setpoint", 3: "inlet_valve"}
INITIAL = [40, 0, 50, 1]

log = logging.getLogger("process_sim")
peer = contextvars.ContextVar("peer", default="unknown")


def step(level: int, setpoint: int, inlet: int) -> tuple[int, int]:
    """Advance one second. Returns (level, pump)."""
    # The controller runs the pump to hold the level at the setpoint.
    pump = 1 if level > setpoint else 0
    if inlet:
        level += 1
    if pump:
        level -= 2
    return min(100, max(0, level)), pump


class LoggingContext(ModbusSlaveContext):
    def setValues(self, fc_as_hex, address, values):
        kind = self.decode(fc_as_hex)
        before = list(self.getValues(fc_as_hex, address, len(values)))
        super().setValues(fc_as_hex, address, values)
        for offset, (old, new) in enumerate(zip(before, values)):
            reg = address + offset
            name = REGISTER_NAMES.get(reg, "unused") if kind in ("h", "i") else f"table_{kind}"
            log.info(
                "modbus write src=%s fc=%d register=%d name=%s old=%d new=%d",
                peer.get(), fc_as_hex, reg, name, int(old), int(new),
            )


class PeerHandler(ServerRequestHandler):
    async def handle_request(self):
        addr = self.transport.get_extra_info("peername") if self.transport else None
        peer.set(str(addr[0]) if addr else "unknown")
        await super().handle_request()


class LoggingServer(ModbusTcpServer):
    def callback_new_connection(self):
        return PeerHandler(self, self.trace_packet, self.trace_pdu, self.trace_connect)


def build_context():
    # Index 0 is unused so client address 0 reads the first process value.
    holding = ModbusSequentialDataBlock(0, [0] + INITIAL + [0] * 16)
    slave = LoggingContext(hr=holding, ir=holding)
    return holding, ModbusServerContext(slaves=slave, single=True)


def setup_logging(path: str) -> None:
    fmt = logging.Formatter("%(asctime)sZ %(message)s", "%Y-%m-%dT%H:%M:%S")
    fmt.converter = time.gmtime
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if path:
        handlers.append(logging.handlers.RotatingFileHandler(path, maxBytes=5_000_000, backupCount=3))
    for handler in handlers:
        handler.setFormatter(fmt)
        log.addHandler(handler)
    log.setLevel(logging.INFO)


async def control(holding, interval: float) -> None:
    level = INITIAL[0]
    while True:
        setpoint = holding.getValues(3, 1)[0]
        inlet = holding.getValues(4, 1)[0]
        level, pump = step(level, setpoint, inlet)
        holding.setValues(2, [pump])
        holding.setValues(1, [level])
        await asyncio.sleep(interval)


async def serve(bind: str, port: int, interval: float) -> None:
    holding, context = build_context()
    server = LoggingServer(context, address=(bind, port))
    task = asyncio.create_task(control(holding, interval))
    log.info("simulator started port=%d setpoint=%d", port, INITIAL[2])
    try:
        await server.serve_forever()
    finally:
        task.cancel()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--bind", default="0.0.0.0")
    parser.add_argument("--log", default="")
    parser.add_argument("--interval", type=float, default=1.0)
    args = parser.parse_args()
    setup_logging(args.log)
    asyncio.run(serve(args.bind, args.port, args.interval))


if __name__ == "__main__":
    main()
