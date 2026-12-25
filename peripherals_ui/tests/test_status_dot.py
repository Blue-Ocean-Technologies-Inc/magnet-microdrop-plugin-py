# (C) Copyright 2024-2026 Blue Ocean Technologies, Inc., Toronto, ON
# All rights reserved.
#
# This software is provided without warranty under the terms of the AGPL-3.0
# license included in LICENSE and may be redistributed only under the
# conditions described in the aforementioned license. The license is also
# available online at https://www.gnu.org/licenses/agpl-3.0.txt
#
# Thanks for using Microdrop open source!

"""The pane's status dot offers a search exactly while none is running."""

# Third-party imports.
import pytest

# Microdrop package imports.
from peripheral_controller.consts import START_DEVICE_MONITORING
from peripherals_ui.model import PeripheralModel
from peripherals_ui.z_stage import view_model as view_model_module
from peripherals_ui.z_stage.view_model import ZStageViewModel


@pytest.fixture
def published(monkeypatch):
    topics = []
    monkeypatch.setattr(
        view_model_module,
        "publish_message",
        lambda message, topic: topics.append(topic),
    )

    return topics


@pytest.fixture
def view_model():
    return ZStageViewModel(model=PeripheralModel())


def test_the_dot_follows_the_backend_search(view_model):
    offered = []
    view_model.view_signals.search_enabled_changed.connect(offered.append)

    view_model.model.searching = True
    view_model.model.searching = False

    assert offered == [False, True]


def test_a_stopped_search_can_be_started_again(view_model, published):
    view_model.search_connection()
    view_model.model.searching = True
    view_model.search_connection()
    view_model.model.searching = False
    view_model.search_connection()

    assert published == [START_DEVICE_MONITORING] * 2
