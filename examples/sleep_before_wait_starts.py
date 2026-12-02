import time

import pytest

from selene import browser, have
from selene.core.wait import Wait
from tests import resources


def sleep_before_wait_starts(seconds: float = 1.0):
    def sleep_on_wait(wait: Wait):
        def sleep_on_wait_decorator(for_):
            def decorated(fn):
                time.sleep(seconds)
                return for_(fn)

            return decorated

        return sleep_on_wait_decorator

    return sleep_on_wait


@pytest.fixture(scope='function', autouse=True)
def browser_management():
    browser.config._wait_decorator = sleep_before_wait_starts(seconds=1.0)

    yield


def test_sleep_before_wait_starts():
    """
    Slows down every Selene command and assertion that uses `Wait`
    by sleeping `seconds` before the wait starts, mimicking human pacing.
    """
    browser.open(resources.TODOMVC_URL)

    browser.element('#new-todo').type('a').press_enter()
    browser.element('#new-todo').type('b').press_enter()
    browser.element('#new-todo').type('c').press_enter()

    browser.all('#todo-list>li').should(have.texts('a', 'b', 'c'))
