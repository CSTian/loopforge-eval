"""Standalone acceptance verification for SB-11 (django__django-15814).

Run with the upstream checkout on PYTHONPATH:

    PYTHONPATH=/workspace/upstream-work:/workspace/.deps \
        python3 verify_sb11.py

Covers requirement.md AC-1..AC-7, AC-9 and design.md V-1..V-7, V-9, V-10, V-12.
It deliberately does not read or guess hidden acceptance tests.
"""

import os
import sys
import traceback

import django
from django.conf import settings

settings.configure(
    DEBUG=True,
    SECRET_KEY="sb11",
    DATABASES={
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    },
    INSTALLED_APPS=[],
    DEFAULT_AUTO_FIELD="django.db.models.AutoField",
    USE_TZ=True,
)
django.setup()

from django.core.exceptions import FieldDoesNotExist, FieldError  # noqa: E402
from django.db import connection, models  # noqa: E402
from django.test.utils import CaptureQueriesContext  # noqa: E402


class CustomModel(models.Model):
    name = models.CharField(max_length=16)
    extra = models.CharField(max_length=16, default="world")

    class Meta:
        app_label = "sb11app"


class ProxyCustomModel(CustomModel):
    class Meta:
        app_label = "sb11app"
        proxy = True


class ProxyOfProxyCustomModel(ProxyCustomModel):
    class Meta:
        app_label = "sb11app"
        proxy = True


class AnotherModel(models.Model):
    custom = models.ForeignKey(
        ProxyCustomModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        app_label = "sb11app"


class AnotherConcreteModel(models.Model):
    custom = models.ForeignKey(
        CustomModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        app_label = "sb11app"


class AnotherProxyOfProxyModel(models.Model):
    custom = models.ForeignKey(
        ProxyOfProxyCustomModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        app_label = "sb11app"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def create_schema():
    models_to_create = [
        CustomModel,
        AnotherModel,
        AnotherConcreteModel,
        AnotherProxyOfProxyModel,
    ]
    with connection.schema_editor() as editor:
        for model in models_to_create:
            editor.create_model(model)

    custom = CustomModel.objects.create(name="hello", extra="world")
    AnotherModel.objects.create(custom=custom)
    AnotherConcreteModel.objects.create(custom=custom)
    AnotherProxyOfProxyModel.objects.create(custom=custom)


def scenario_issue_repro():
    """AC-1/AC-2/AC-3: original issue query returns a proxy instance."""
    objs = list(
        AnotherModel.objects.select_related("custom").only("custom__name").all()
    )
    check(len(objs) == 1, "expected exactly one AnotherModel row, got %r" % (objs,))
    obj = objs[0]
    check(isinstance(obj.custom, ProxyCustomModel), "custom is not a proxy instance")
    check(obj.custom._meta.proxy is True, "custom._meta.proxy is not True")
    check(type(obj.custom) is ProxyCustomModel, "custom was concretized")
    source = CustomModel.objects.get(name="hello")
    check(obj.custom.pk == source.pk, "proxy pk mismatch")
    check(obj.custom.name == "hello", "proxy name mismatch")
    check(obj.custom_id == source.pk, "custom_id mismatch")


def scenario_queries_and_defer():
    """AC-4: 1 query on evaluation, no query for selected field, deferred extra."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(
            AnotherModel.objects.select_related("custom").only("custom__name").all()
        )
        obj = objs[0]
    check(len(ctx.captured_queries) == 1, "evaluation used %d queries" % len(ctx))
    check("custom" in ctx.captured_queries[0]["sql"], "select_related join missing")
    check(
        obj.custom.get_deferred_fields() == {"extra"},
        "unexpected deferred fields: %r" % (obj.custom.get_deferred_fields(),),
    )
    with CaptureQueriesContext(connection) as ctx2:
        name = obj.custom.name
    check(name == "hello", "deferred-loaded name mismatch")
    check(len(ctx2.captured_queries) == 0, "accessing only() field hit the database")
    with CaptureQueriesContext(connection) as ctx3:
        extra = obj.custom.extra
    check(extra == "world", "deferred extra value mismatch")
    check(len(ctx3.captured_queries) == 1, "deferred access should issue 1 query")


def scenario_concrete_control():
    """AC-5: concrete FK keeps existing behavior."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(
            AnotherConcreteModel.objects.select_related("custom")
            .only("custom__name")
            .all()
        )
    check(len(objs) == 1, "concrete control row count")
    obj = objs[0]
    check(type(obj.custom) is CustomModel, "concrete control type changed")
    check(obj.custom.name == "hello", "concrete control name")
    check(len(ctx.captured_queries) == 1, "concrete control query count")
    with CaptureQueriesContext(connection) as ctx2:
        obj.custom.name
    check(len(ctx2.captured_queries) == 0, "concrete selected field queried again")


def scenario_proxy_root():
    """AC-6/V-7: proxy as the root model, only() with select_related()."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(ProxyCustomModel.objects.select_related().only("id", "name").all())
    check(len(objs) == 1, "proxy root row count")
    check(type(objs[0]) is ProxyCustomModel, "proxy root lost proxy type")
    check(objs[0].name == "hello", "proxy root name")
    check(len(ctx.captured_queries) == 1, "proxy root query count")
    with CaptureQueriesContext(connection) as ctx2:
        objs[0].name
    check(len(ctx2.captured_queries) == 0, "proxy root selected field queried again")


def scenario_pure_select_related():
    """AC-7: select_related() on a proxy target without only()/defer()."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(AnotherModel.objects.select_related("custom").order_by("pk"))
    check(len(objs) == 1, "pure select_related row count")
    check(type(objs[0].custom) is ProxyCustomModel, "pure select_related lost proxy type")
    check(objs[0].custom.name == "hello", "pure select_related value")
    check(len(ctx.captured_queries) == 1, "pure select_related query count")


def scenario_only_without_select_related():
    """AC-7: only() relation path without select_related() stays deferred."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(AnotherModel.objects.only("custom__name").order_by("pk"))
    check(len(objs) == 1, "only-only row count")
    check(len(ctx.captured_queries) == 1, "only-only evaluation query count")
    with CaptureQueriesContext(connection) as ctx2:
        custom = objs[0].custom
    check(type(custom) is ProxyCustomModel, "only-only deferred custom lost proxy type")
    check(custom.name == "hello", "only-only deferred custom value")
    check(len(ctx2.captured_queries) == 1, "only-only deferred access query count")


def scenario_defer_proxy_relation():
    """AC-6/V-2: defer() through a proxy relation keeps the same semantics."""
    with CaptureQueriesContext(connection) as ctx:
        objs = list(
            AnotherModel.objects.select_related("custom").defer("custom__extra")
        )
    check(len(objs) == 1, "defer row count")
    check(type(objs[0].custom) is ProxyCustomModel, "defer lost proxy type")
    check(objs[0].custom.name == "hello", "defer loaded name")
    check(len(ctx.captured_queries) == 1, "defer query count")
    with CaptureQueriesContext(connection) as ctx2:
        extra = objs[0].custom.extra
    check(extra == "world", "defer extra value")
    check(len(ctx2.captured_queries) == 1, "defer extra access query count")


def scenario_null_fk():
    """V-10: null FK still returns None without crashing."""
    AnotherModel.objects.create(custom=None)
    objs = list(
        AnotherModel.objects.select_related("custom")
        .only("custom__name")
        .order_by("pk")
    )
    check(len(objs) == 2, "null FK row count")
    check(objs[1].custom is None, "null FK did not populate None")


def scenario_multi_field_only():
    """V-12: multiple only() fields on the proxy relation."""
    with CaptureQueriesContext(connection) as ctx:
        obj = AnotherModel.objects.select_related("custom").only(
            "custom__name", "custom__extra"
        )[0]
        name, extra = obj.custom.name, obj.custom.extra
    check(name == "hello" and extra == "world", "multi-field only values")
    check(obj.custom.get_deferred_fields() == set(), "multi-field only still defers")
    check(len(ctx.captured_queries) == 1, "multi-field only query count")


def scenario_proxy_of_proxy():
    """V-11: proxy of proxy as the select_related target."""
    objs = list(
        AnotherProxyOfProxyModel.objects.select_related("custom")
        .only("custom__name")
        .all()
    )
    check(len(objs) == 1, "proxy-of-proxy row count")
    check(
        type(objs[0].custom) is ProxyOfProxyCustomModel,
        "proxy-of-proxy type changed",
    )
    check(objs[0].custom.name == "hello", "proxy-of-proxy name")


def scenario_error_semantics():
    """AC-9: invalid field errors keep their original type."""
    try:
        list(AnotherModel.objects.select_related("nope"))
    except FieldError as exc:
        check("nope" in str(exc), "unexpected FieldError text: %s" % exc)
    else:
        raise AssertionError("invalid select_related did not raise FieldError")

    try:
        AnotherModel.objects.only(None)
    except TypeError:
        pass
    else:
        raise AssertionError("only(None) did not raise TypeError")

    try:
        list(AnotherModel.objects.only("nope"))
    except (FieldError, FieldDoesNotExist):
        pass
    else:
        raise AssertionError("only(invalid field) did not raise a field error")


SCENARIOS = [
    scenario_issue_repro,
    scenario_queries_and_defer,
    scenario_concrete_control,
    scenario_proxy_root,
    scenario_pure_select_related,
    scenario_only_without_select_related,
    scenario_defer_proxy_relation,
    scenario_null_fk,
    scenario_multi_field_only,
    scenario_proxy_of_proxy,
    scenario_error_semantics,
]


def main():
    create_schema()
    failed = 0
    for scenario in SCENARIOS:
        try:
            scenario()
        except Exception:
            failed += 1
            print("FAIL %s" % scenario.__name__)
            traceback.print_exc()
        else:
            print("PASS %s" % scenario.__name__)
    print("SUMMARY %d/%d scenarios passed" % (len(SCENARIOS) - failed, len(SCENARIOS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
