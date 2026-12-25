# (C) Copyright 2024-2026 Blue Ocean Technologies, Inc., Toronto, ON
# All rights reserved.
#
# This software is provided without warranty under the terms of the AGPL-3.0
# license included in LICENSE and may be redistributed only under the
# conditions described in the aforementioned license. The license is also
# available online at https://www.gnu.org/licenses/agpl-3.0.txt
#
# Thanks for using Microdrop open source!

# enthought imports

# Enthought library imports.
from envisage.ids import PREFERENCES_CATEGORIES, PREFERENCES_PANES
from pyface.action.schema.schema_addition import SchemaAddition
from traits.api import List, observe

# Microdrop package imports.
from peripheral_controller.consts import MR_BOX_HWID, START_DEVICE_MONITORING
from template_status_and_controls.base_plugin import BaseStatusPlugin
from user_help_plugin.consts import TUTORIAL_ORDER_HARDWARE, TUTORIALS, TutorialEntry

# Microdrop utils imports.
from microdrop_utils.dramatiq_pub_sub_helpers import publish_message
from microdrop_utils.hardware_device_monitoring_helpers import (
    check_connected_ports_hwid,
)

# Local imports.
from .consts import ACTOR_TOPIC_DICT, MAGNET_TUTORIAL_HTML_PATH, PKG

# Logger import.
from logger.logger_service import get_logger

logger = get_logger(__name__)


class PeripheralUiPlugin(BaseStatusPlugin):
    """Contributes the peripheral (Z-Stage) status UI view.

    On the status-and-controls template: the base supplies the TASK_EXTENSIONS
    (dock pane + Tools menu) and ACTOR_TOPIC_ROUTES contributions; this class
    adds the preferences pane/category, the Help > Tutorials page and the
    startup connection probe.
    """

    id = PKG + ".plugin"
    name = PKG.title().replace("_", " ")

    preferences_panes = List(contributes_to=PREFERENCES_PANES)
    preferences_categories = List(contributes_to=PREFERENCES_CATEGORIES)
    tutorials = List(contributes_to=TUTORIALS)

    # ------------------------------------------------------------------ #
    # BaseStatusPlugin factory hooks                                       #
    # ------------------------------------------------------------------ #
    def _get_dock_pane_class(self):
        from .dock_pane import PeripheralStatusDockPane

        return PeripheralStatusDockPane

    def _get_actor_topic_dict(self) -> dict:
        return ACTOR_TOPIC_DICT

    def _get_menu_additions(self) -> list:
        from .menus import tools_menu_factory

        return [
            SchemaAddition(
                factory=tools_menu_factory,
                path="MenuBar/Tools",
            )
        ]

    # ------------------------------------------------------------------ #
    # Preferences contributions                                            #
    # ------------------------------------------------------------------ #
    def _preferences_panes_default(self):
        from .preferences import PeripheralPreferencesPane

        return [PeripheralPreferencesPane]

    def _preferences_categories_default(self):
        from .preferences import peripherals_tab

        return [peripherals_tab]

    # ------------------------------------------------------------------ #
    # Help > Tutorials contribution                                        #
    # ------------------------------------------------------------------ #
    def _tutorials_default(self):
        return [
            TutorialEntry(
                title="Magnet (Z-Stage) Tutorial",
                path=MAGNET_TUTORIAL_HTML_PATH,
                order=TUTORIAL_ORDER_HARDWARE + 35,
            )
        ]

    # ------------------------------------------------------------------ #
    # Startup connection probe                                             #
    # ------------------------------------------------------------------ #
    @observe("application:extra_plugins_loaded")
    def _on_app_initialized(self, event):
        # check if peripheral board connected
        if check_connected_ports_hwid(MR_BOX_HWID):
            logger.critical(
                "Peripheral Board Maybe Connected: Requesting Peripheral Board Search"
            )
            publish_message(message="", topic=START_DEVICE_MONITORING)
        else:
            logger.info(
                "Peripheral Board not connected. To start search, goto tools menu:"
                "Tools -> Peripherals -> Z-Stage -> Search Connection or use "
                "the peripheral UI Dock Pane button."
            )
