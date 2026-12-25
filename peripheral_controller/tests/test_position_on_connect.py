# (C) Copyright 2024-2026 Blue Ocean Technologies, Inc., Toronto, ON
# All rights reserved.
#
# This software is provided without warranty under the terms of the AGPL-3.0
# license included in LICENSE and may be redistributed only under the
# conditions described in the aforementioned license. The license is also
# available online at https://www.gnu.org/licenses/agpl-3.0.txt
#
# Thanks for using Microdrop open source!

"""The stage position is announced on connect, by reading it only."""

# Standard library imports.
import threading
from types import SimpleNamespace

# Third-party imports.
import pytest

# Microdrop package imports.
from peripheral_controller.consts import DEVICE_NAME, ZSTAGE_POSITION_UPDATED
from peripheral_controller.services import peripheral_monitor_mixin_service
from peripheral_controller.services.peripheral_monitor_mixin_service import (
    PeripheralMonitorMixinService,
)


class ReadOnlyStage:
    """A stage that answers its position and fails on anything else, a write
    included."""

    __slots__ = ()

    @property
    def position(self):
        return 18.5


def _proxy(stage):
    return SimpleNamespace(transaction_lock=threading.RLock(), zstage=stage)


@pytest.fixture
def published(monkeypatch):
    messages = []
    monkeypatch.setattr(
        peripheral_monitor_mixin_service,
        "publish_message",
        lambda message, topic: messages.append((topic, message)),
    )

    return messages


@pytest.fixture
def service():
    service = PeripheralMonitorMixinService()
    # The traits the controller base brings to the composed class.
    service._device_name = DEVICE_NAME
    service.proxy = None
    # The CONNECTED signal arrives while the proxy is still being built.
    service.connection_active = True

    return service


def test_connecting_publishes_the_position(service, published, monkeypatch):
    monkeypatch.setattr(service, "_make_proxy", lambda port: _proxy(ReadOnlyStage()))

    service._connect_to_device("COM5")

    assert published == [(ZSTAGE_POSITION_UPDATED, "18.5")]


def test_a_repeated_connected_signal_publishes_the_position(service, published):
    service.proxy = _proxy(ReadOnlyStage())

    service.on_connected_signal("ZStage_connected")

    assert published == [(ZSTAGE_POSITION_UPDATED, "18.5")]


def test_a_signal_ahead_of_the_proxy_publishes_nothing(service, published):
    service.on_connected_signal("connected")

    assert published == []


def test_an_unreadable_position_keeps_the_connection(service, published, monkeypatch):
    # No ``position`` attribute: the read raises.
    monkeypatch.setattr(service, "_make_proxy", lambda port: _proxy(object()))

    service._connect_to_device("COM5")

    assert published == []
    assert service.proxy is not None
    assert service.connection_active
