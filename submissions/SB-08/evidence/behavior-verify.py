"""SB-08 behavior verification for django__django-12209.

Runs against a Django source tree supplied through PYTHONPATH.
Exit 0 means every behavior check passed.
"""
import uuid

from django.conf import settings

settings.configure(
    DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
    INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth'],
    SECRET_KEY='sb08-verification',
    USE_TZ=True,
)

import django

django.setup()

from django.db import IntegrityError, connection, models, transaction
from django.test.utils import CaptureQueriesContext


class Sample(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100, blank=True)

    class Meta:
        app_label = 'verify'


class NoDefault(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=100, blank=True)

    class Meta:
        app_label = 'verify'


def sqls(captured):
    return [q['sql'].lstrip().split()[0].upper() for q in captured.captured_queries]


def check(label, condition, detail=''):
    if not condition:
        raise AssertionError('%s failed: %s' % (label, detail))
    print('%s: %s' % (label, detail))


def main():
    with connection.schema_editor() as editor:
        editor.create_model(Sample)
        editor.create_model(NoDefault)

    # B1 / AC-1: explicit existing pk -> UPDATE, fields updated, row count stable.
    s0 = Sample.objects.create(name='a')
    s1 = Sample(pk=s0.pk, name='Test 1')
    with CaptureQueriesContext(connection) as captured:
        s1.save()
    check('B1 explicit existing pk', sqls(captured)[:1] == ['UPDATE'], sqls(captured))
    check('B1 row count', Sample.objects.count() == 1, 'count=%d' % Sample.objects.count())
    check('B1 field updated', Sample.objects.get(pk=s0.pk).name == 'Test 1', Sample.objects.get(pk=s0.pk).name)
    check('B1 pk preserved', s1.pk == s0.pk, str(s1.pk))

    # B2 / AC-2: explicit missing pk -> UPDATE then INSERT, exactly one row.
    missing = uuid.uuid4()
    with CaptureQueriesContext(connection) as captured:
        Sample(pk=missing, name='b').save()
    check('B2 explicit missing pk', sqls(captured)[:2] == ['UPDATE', 'INSERT'], sqls(captured))
    check('B2 inserted once', Sample.objects.filter(pk=missing).count() == 1)

    # B3 / AC-3: default-generated pk -> a single INSERT, no wasted UPDATE.
    with CaptureQueriesContext(connection) as captured:
        default_obj = Sample.objects.create(name='c')
    check('B3 default pk', sqls(captured) == ['INSERT'], sqls(captured))
    check('B3 pk generated', default_obj.pk is not None and Sample.objects.filter(pk=default_obj.pk).exists())

    # B4 / AC-4: force_insert keeps its meaning.
    try:
        with transaction.atomic():
            Sample(pk=s0.pk, name='forced').save(force_insert=True)
    except IntegrityError:
        check('B4 force_insert', True, 'IntegrityError as expected')
    else:
        raise AssertionError('B4 force_insert did not raise IntegrityError')
    check('B4 original unchanged', Sample.objects.get(pk=s0.pk).name == 'Test 1')

    # B5: update_fields on an explicit existing pk is a restricted UPDATE.
    Sample(pk=s0.pk, name='via update_fields').save(update_fields=['name'])
    check('B5 update_fields', Sample.objects.get(pk=s0.pk).name == 'via update_fields')

    # B6: pk without a default keeps the legacy update path.
    nd_pk = uuid.uuid4()
    NoDefault.objects.create(pk=nd_pk, name='old')
    with CaptureQueriesContext(connection) as captured:
        NoDefault(pk=nd_pk, name='new').save()
    check('B6 no-default explicit pk', sqls(captured)[:1] == ['UPDATE'], sqls(captured))
    check('B6 no-default field updated', NoDefault.objects.get(pk=nd_pk).name == 'new')

    # B7: raw save (loaddata path) on an explicit existing pk updates in place.
    raw_pk = uuid.uuid4()
    Sample(pk=raw_pk, name='raw old').save_base(raw=True)
    count_before_raw_update = Sample.objects.count()
    Sample(pk=raw_pk, name='raw new').save_base(raw=True)
    check(
        'B7 raw existing pk',
        Sample.objects.count() == count_before_raw_update,
        'count=%d' % Sample.objects.count(),
    )
    check('B7 raw field updated', Sample.objects.get(pk=raw_pk).name == 'raw new')

    # B8: raw save on an explicit missing pk inserts.
    raw_missing = uuid.uuid4()
    Sample(pk=raw_missing, name='raw missing').save_base(raw=True)
    check('B8 raw missing pk', Sample.objects.filter(pk=raw_missing).count() == 1)

    print('B1-B8 behavior checks passed')


if __name__ == '__main__':
    main()
