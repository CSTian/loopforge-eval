#!/usr/bin/env python3
"""Assert SB-33 autodoc behavior from a Sphinx text-builder output file.

Usage: repro_assert.py INDEX_TXT [BUILD_LOG]

Sections are recognised by an underlined title (=== or ---).  The
expectations encode the post-fix behaviour required by AC-1..AC-6.
"""
import sys


def parse_sections(text):
    lines = text.splitlines()
    sections = {}
    current = None
    body = []
    i = 0
    while i < len(lines):
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ''
        is_heading = (
            line.strip()
            and nxt.strip()
            and set(nxt.strip()) <= {'=', '-'}
            and len(nxt.strip()) >= len(line.strip())
        )
        if is_heading:
            if current is not None:
                sections[current] = '\n'.join(body)
            current = line.strip()
            body = []
            i += 2
            continue
        if current is not None:
            body.append(line)
        i += 1
    if current is not None:
        sections[current] = '\n'.join(body)
    return sections


def main():
    index_path = sys.argv[1]
    log_path = sys.argv[2] if len(sys.argv) > 2 else None
    sections = parse_sections(open(index_path, encoding='utf-8').read())

    failures = []

    def check(name, body, must_have=(), must_not_have=()):
        for needle in must_have:
            if needle not in body:
                failures.append('%s: missing %r' % (name, needle))
        for needle in must_not_have:
            if needle in body:
                failures.append('%s: unexpected %r' % (name, needle))

    check('Empty list', sections.get('Empty list', ''),
          must_not_have=('empty_list.foo(', 'empty_list.bar(', 'empty_list.baz('))
    check('Empty tuple', sections.get('Empty tuple', ''),
          must_not_have=('empty_tuple.foo(', 'empty_tuple.bar(', 'empty_tuple.baz('))
    check('No __all__', sections.get('No __all__', ''),
          must_have=('no_all.foo()',))
    check('Non-empty __all__', sections.get('Non-empty __all__', ''),
          must_have=('some_all.foo()',), must_not_have=('some_all.bar(',))
    check('Empty list ignored module all', sections.get('Empty list ignored module all', ''),
          must_have=('empty_list.bar()', 'empty_list.baz()', 'empty_list.foo()'))
    check('Empty list explicit members', sections.get('Empty list explicit members', ''),
          must_have=('empty_list.foo()',),
          must_not_have=('empty_list.bar(', 'empty_list.baz('))
    check('Invalid __all__ string', sections.get('Invalid __all__ string', ''),
          must_have=('bad_all.foo()', 'bad_all.bar()'))
    check('Invalid __all__ element', sections.get('Invalid __all__ element', ''),
          must_have=('bad_all_elem.foo()',))

    if log_path:
        log = open(log_path, encoding='utf-8').read()
        all_warnings = [line for line in log.splitlines() if '__all__ should be' in line]
        if len(all_warnings) != 2:
            failures.append('expected 2 invalid-__all__ warnings, got %d: %r'
                            % (len(all_warnings), all_warnings))
        for mod in ('bad_all', 'bad_all_elem'):
            if not any('(in module %s)' % mod in line for line in all_warnings):
                failures.append('missing invalid-__all__ warning for %s' % mod)
        if '__all__ raises an error' in log:
            failures.append('unexpected __all__ AttributeError warning')
        for mod in ('empty_list', 'empty_tuple'):
            if any('not' in line and mod in line for line in all_warnings):
                failures.append('unexpected __all__ warning for %s' % mod)

    if failures:
        print('FAIL')
        for failure in failures:
            print(' - ' + failure)
        return 1
    print('PASS: all SB-33 expectations met (%d sections checked)' % len(sections))
    return 0


if __name__ == '__main__':
    sys.exit(main())
