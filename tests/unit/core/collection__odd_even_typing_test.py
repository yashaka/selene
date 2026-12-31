from __future__ import annotations

import ast
from pathlib import Path

from selene.core._elements import All
from selene.core.configuration import Config
from selene.core.locator import Locator
from selene.web._elements import Collection, Element


def _find_class_node(file_path: Path, class_name: str) -> ast.ClassDef:
    tree = ast.parse(file_path.read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            return node
    raise AssertionError(f'Class {class_name} not found in {file_path}')


def _methods_by_name(class_node: ast.ClassDef, name: str) -> list[ast.FunctionDef]:
    return [
        node
        for node in class_node.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    ]


def test_web_collection_odd_and_even_return_collection_slices():
    items = ['first', 'second', 'third', 'fourth']
    collection = Collection(
        Locator("browser.all('.item')", lambda: items),  # type: ignore[arg-type, return-value]
        Config(),
    )

    even = collection.even
    odd = collection.odd

    assert isinstance(even, Collection)
    assert isinstance(odd, Collection)
    assert even.locate() == ['second', 'fourth']
    assert odd.locate() == ['first', 'third']
    assert str(even) == "browser.all('.item')[1::2]"
    assert str(odd) == "browser.all('.item')[::2]"
    assert isinstance(collection[0], Element)
    assert isinstance(collection[1:3], Collection)


def test_web_collection_odd_even_and_getitem_annotations():
    assert Collection.even.fget is not None
    assert Collection.odd.fget is not None
    assert Collection.even.fget.__annotations__['return'] == 'Collection'
    assert Collection.odd.fget.__annotations__['return'] == 'Collection'

    assert All.even.fget is not None
    assert All.odd.fget is not None
    assert All.even.fget.__annotations__['return'] == 'Self'
    assert All.odd.fget.__annotations__['return'] == 'Self'


def test_web_elements_stub_defines_collection_odd_even_and_getitem_overloads():
    stub_path = Path(__file__).resolve().parents[3] / 'selene' / 'web' / '_elements.pyi'
    collection_cls = _find_class_node(stub_path, 'Collection')

    even_methods = _methods_by_name(collection_cls, 'even')
    odd_methods = _methods_by_name(collection_cls, 'odd')
    getitem_methods = _methods_by_name(collection_cls, '__getitem__')

    assert len(even_methods) == 1
    assert even_methods[0].returns is not None
    assert ast.unparse(even_methods[0].returns) == 'Collection'

    assert len(odd_methods) == 1
    assert odd_methods[0].returns is not None
    assert ast.unparse(odd_methods[0].returns) == 'Collection'

    assert len(getitem_methods) == 2
    assert [
        ast.unparse(method.returns)
        for method in getitem_methods
        if method.returns is not None
    ] == ['Element', 'Collection']
    for method in getitem_methods:
        decorator_names = [ast.unparse(d) for d in method.decorator_list]
        assert 'overload' in decorator_names


def test_mobile_elements_defines_all_elements_odd_even_and_getitem_overloads():
    mobile_path = (
        Path(__file__).resolve().parents[3]
        / 'selene'
        / 'support'
        / '_mobile'
        / 'elements.py'
    )
    all_elements_cls = _find_class_node(mobile_path, 'AllElements')

    even_methods = _methods_by_name(all_elements_cls, 'even')
    odd_methods = _methods_by_name(all_elements_cls, 'odd')
    getitem_methods = _methods_by_name(all_elements_cls, '__getitem__')

    assert len(even_methods) == 1
    assert even_methods[0].returns is not None
    assert ast.unparse(even_methods[0].returns) == 'AllElements'

    assert len(odd_methods) == 1
    assert odd_methods[0].returns is not None
    assert ast.unparse(odd_methods[0].returns) == 'AllElements'

    overloaded_returns = [
        ast.unparse(method.returns)
        for method in getitem_methods
        if any(ast.unparse(d) == 'overload' for d in method.decorator_list)
        and method.returns is not None
    ]
    assert overloaded_returns == ['Element', 'AllElements']
