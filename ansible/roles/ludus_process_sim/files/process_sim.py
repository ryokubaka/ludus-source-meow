#!/usr/bin/env python3
"""Modbus TCP tank-and-pump process simulator.

Holding registers (0-based client address; pymodbus maps client address N to
datastore index N+1):
  0  tank level percent (0-100)
  1  pump state (0 stopped, 1 running), set by the controller
  2  level setpoint percent
  3  inlet valve (0 closed, 1 open)
"""

from __future__ import annotations

import argparse
import threading
import time

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusServerContext,
    ModbusSlaveContext,
)
from pymodbus.server import StartTcpServer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--bind", default="0.0.0.0")
    args = parser.parse_args()

    # Index 0 is unused so client address 0 reads the first process value.
    holding = ModbusSequentialDataBlock(0, [0, 40, 0, 50, 1] + [0] * 16)
    slave = ModbusSlaveContext(hr=holding, ir=holding)
    context = ModbusServerContext(slaves=slave, single=True)

    def loop() -> None:
        level = 40
        while True:
            setpoint = holding.getValues(3, 1)[0]
            inlet = holding.getValues(4, 1)[0]
            # The controller runs the pump to hold the level at the setpoint.
            pump = 1 if level > setpoint else 0
            if inlet:
                level += 1
            if pump:
                level -= 2
            level = min(100, max(0, level))
            holding.setValues(2, [pump])
            holding.setValues(1, [level])
            time.sleep(1)

    threading.Thread(target=loop, daemon=True).start()
    StartTcpServer(context=context, address=(args.bind, args.port))


if __name__ == "__main__":
    main()
