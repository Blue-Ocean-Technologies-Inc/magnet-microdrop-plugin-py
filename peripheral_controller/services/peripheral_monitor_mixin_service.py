# (C) Copyright 2024-2026 Blue Ocean Technologies, Inc., Toronto, ON
# All rights reserved.
#
# This software is provided without warranty under the terms of the AGPL-3.0
# license included in LICENSE and may be redistributed only under the
# conditions described in the aforementioned license. The license is also
# available online at https://www.gnu.org/licenses/agpl-3.0.txt
#
# Thanks for using Microdrop open source!

# Enthought library imports.
from traits.api import List, Str, provides

# Microdrop package imports.
from peripheral_device_controller_base.services.peripheral_device_monitor_mixin_service import (  # noqa: E501 -- dotted module path can't be shortened
    PeripheralDeviceMonitorMixinService,
)

# Microdrop utils imports.
from microdrop_utils.dramatiq_peripheral_serial_proxy import (
    DramatiqPeripheralSerialProxy,
)
from microdrop_utils.dramatiq_pub_sub_helpers import publish_message

# Local imports.
from ..consts import DEVICE_NAME, MR_BOX_HWID, ZSTAGE_POSITION_UPDATED
from ..interfaces.i_peripheral_control_mixin_service import (
    IPeripheralControlMixinService,
)

# Logger import.
from logger.logger_service import get_logger

logger = get_logger(__name__)


@provides(IPeripheralControlMixinService)
class PeripheralMonitorMixinService(PeripheralDeviceMonitorMixinService):
    """Monitors for the z-stage magnet (mr-box peripheral board) connection."""

    id = Str(f"{DEVICE_NAME}_monitor_mixin_service")
    name = Str(f"{DEVICE_NAME.title()} Monitor Mixin")

    _default_hwids = List(Str, [MR_BOX_HWID])

    def _make_proxy(self, port_name):
        return DramatiqPeripheralSerialProxy(port=port_name)

    def _connect_to_device(self, port_name):
        """Connect, then announce the position. The proxy signals connected
        while it is still being built, before a position can be read, so
        on_connected_signal cannot cover the first connect."""
        super()._connect_to_device(port_name)
        self._publish_position()

    def on_connected_signal(self, message):
        """Announce the position too when the connection is re-announced, for
        a pane opened after the board connected."""
        super().on_connected_signal(message)
        self._publish_position()

    def _publish_position(self):
        """Publish the position the board reports; moves publish it only when
        it changes. Reads only: neither the motor nor the stage is touched."""
        # Held locally: a disconnect may clear it meanwhile.
        proxy = self.proxy

        if proxy is None:
            return

        try:
            # The lock is held across the publish so that a move cannot
            # announce its new position before this older one.
            with proxy.transaction_lock:
                position = proxy.zstage.position
                publish_message(f"{position}", ZSTAGE_POSITION_UPDATED)

        except Exception as e:
            logger.error(f"Could not read the {DEVICE_NAME} position on connect: {e}")
